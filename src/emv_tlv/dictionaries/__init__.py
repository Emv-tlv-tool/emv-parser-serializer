"""
Tag Dictionary — charge le fichier JSON embarqué (tags(4).json)
puis tente de charger un fichier externe placé par l'installateur
dans le dossier dictionaries/ à côté de l'exécutable.

Le chargement est lazy (au premier appel) pour permettre
à un fichier custom_tags.json d'être placé après l'import du module.
"""

import json
import os
import sys

_dict_dir = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = "tags (4).json"

_all_tags: dict[str, dict] | None = None


def _load_tags() -> dict[str, dict]:
    """
    Charge les tags depuis deux sources :
      1. Le dictionnaire embarqué (tags(4).json) dans le package
      2. Un fichier externe optionnel (custom_tags.json) placé par l'installateur
         dans le dossier dictionaries/ à côté de l'exécutable.
    Les tags du fichier externe surchargent ceux du fichier embarqué
    en cas de conflit (même poseidon_tag).
    """
    tags: dict[str, dict] = {}

    # ── 1. Dictionnaire embarqué ────────────────────────────────────
    #     Chemin : src/emv_tlv/dictionaries/tags (4).json (dév)
    #              /tmp/_MEIxxxxx/emv_tlv/dictionaries/tags (4).json (PyInstaller)
    bundled = os.path.join(_dict_dir, JSON_FILE)
    if os.path.exists(bundled):
        with open(bundled, encoding="utf-8") as f:
            for entry in json.load(f):
                tag = entry.get("poseidon_tag")
                if tag:
                    tags[tag] = entry

    # ── 2. Dictionnaire externe (optionnel) ─────────────────────────
    #     Placé par l'installateur Inno Setup à :
    #       {app}\dictionaries\custom_tags.json
    #     où {app} = répertoire d'installation (ex: C:\Program Files\EMV TLV Parser)
    #
    #     Résolution : sys.executable donne le chemin de l'exécutable,
    #     on remonte d'un niveau et on ajoute dictionaries/custom_tags.json
    #
    #     Exemple :
    #       sys.executable = C:\Program Files\EMV TLV Parser\EMV-TLV-Parser.exe
    #       → C:\Program Files\EMV TLV Parser\dictionaries\custom_tags.json
    external = os.path.join(os.path.dirname(sys.executable), "dictionaries", "custom_tags.json")
    if os.path.exists(external):
        with open(external, encoding="utf-8") as f:
            for entry in json.load(f):
                tag = entry.get("poseidon_tag")
                if tag:
                    tags[tag] = entry  # surcharge le tag embarqué si même tag

    return tags


def _get_tags() -> dict[str, dict]:
    """
    Retourne le dictionnaire global, chargé lazy au premier appel.
    """
    global _all_tags
    if _all_tags is None:
        _all_tags = _load_tags()
    return _all_tags


class Dictionary:
    """Unified tag dictionary with lookup utilities."""

    @staticmethod
    def lookup_by_tag(tag: str) -> dict | None:
        """
        Retourne les métadonnées du tag (ou None si inconnu).

        Exemple :
            >>> Dictionary.lookup_by_tag("9F02")
            {'poseidon_tag': '9F02', 'name': 'Amount, Authorised', ...}
        """
        return _get_tags().get(tag)

    @staticmethod
    def lookup_by_name(name: str) -> dict | None:
        """
        Recherche un tag par son nom (insensible à la casse).

        Exemple :
            >>> Dictionary.lookup_by_name("Amount, Authorised")
            {'tag': '9F02', 'poseidon_tag': '9F02', 'name': 'Amount, Authorised', ...}
        """
        for tag_hex, metadata in _get_tags().items():
            if metadata.get("name", "").lower() == name.lower():
                return {"tag": tag_hex, **metadata}
        return None

    @staticmethod
    def has_tag(tag: str) -> bool:
        """Vérifie si un tag existe dans le dictionnaire."""
        return tag in _get_tags()

    @staticmethod
    def get_all_tags() -> list[str]:
        """Retourne la liste de tous les tags connus."""
        return list(_get_tags().keys())

    @staticmethod
    def reload() -> None:
        """
        Force le rechargement des dictionnaires.
        Utile si un fichier custom_tags.json a été ajouté après le premier appel.
        """
        global _all_tags
        _all_tags = _load_tags()

    @staticmethod
    def enhance_node(node: dict) -> dict:
        """
        Enrichit un nœud TLV avec les métadonnées du tag (nom, description, format, ...).
        """
        metadata = Dictionary.lookup_by_tag(node.get("tag", ""))
        if metadata:
            return {
                **node,
                "name": metadata.get("name", ""),
                "description": metadata.get("description", ""),
                "format": metadata.get("value_format") or metadata.get("format", ""),
                "source": metadata.get("source", ""),
                "bytes": metadata.get("bytes"),
                "bitmask": metadata.get("bitmask"),
            }
        return node