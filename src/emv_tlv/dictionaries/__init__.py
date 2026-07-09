"""
Tag Dictionary — charge un seul fichier JSON (tags(4).json)
et fournit des fonctions de recherche par tag ou par nom.
"""

import json
import os
import sys

JSON_FILE = "tags (4).json"


def _get_dict_path(filename: str) -> str:
    """
    Détermine le chemin RÉEL du fichier JSON sur le disque.
    """
    if getattr(sys, 'frozen', False):
        # Mode compilé : l'exe se trouve dans C:\Program Files\EMV TLV Parser\
        base_path = os.path.dirname(sys.executable)
        # On descend dans emv_tlv\dictionaries\ — structure réelle chez toi
        return os.path.join(base_path, "emv_tlv", "dictionaries", filename)
    else:
        # Mode développement (VS Code) : cherche dans le dossier du script
        _dict_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(_dict_dir, filename)


def _load_tags():
    """Charge (ou recharge) le fichier JSON DEPUIS LE DISQUE, à chaque appel."""
    path = _get_dict_path(JSON_FILE)
    with open(path, encoding="utf-8") as f:
        tags_list = json.load(f)

    all_tags = {}
    for entry in tags_list:
        tag = entry.get("poseidon_tag")
        if tag:
            all_tags[tag] = entry
    return all_tags


_all_tags = _load_tags()


class Dictionary:
    """Unified tag dictionary with lookup utilities."""

    @staticmethod
    def reload():
        global _all_tags
        _all_tags = _load_tags()

    @staticmethod
    def lookup_by_tag(tag: str) -> dict | None:
        return _all_tags.get(tag)

    @staticmethod
    def lookup_by_name(name: str) -> dict | None:
        for tag_hex, metadata in _all_tags.items():
            if metadata.get("name", "").lower() == name.lower():
                return {"tag": tag_hex, **metadata}
        return None

    @staticmethod
    def has_tag(tag: str) -> bool:
        return tag in _all_tags

    @staticmethod
    def get_all_tags() -> list[str]:
        return list(_all_tags.keys())

    @staticmethod
    def enhance_node(node: dict) -> dict:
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