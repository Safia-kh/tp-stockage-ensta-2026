from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass
class Node:
    key: str
    prev: Optional["Node"] = None
    next: Optional["Node"] = None


class LRU:

    def __init__(self, N: int, M: int):
        if N <= 0:
            raise ValueError("N doit être > 0")
        if M <= 0:
            raise ValueError("M doit être > 0")
        if M > N:
            raise ValueError("M ne doit pas dépasser N")

        self.N = N
        self.M = M

        self.head: Optional[Node] = None  # MRU
        self.tail: Optional[Node] = None  # LRU
        self.map: dict[str, Node] = {}

    # --------- opérations internes liste doublement chaînée  ---------

    def _remove_node(self, node: Node) -> None:
        """Retire node de la liste """
        if node.prev:
            node.prev.next = node.next
        else:
            # node était head
            self.head = node.next

        if node.next:
            node.next.prev = node.prev
        else:
            # node était tail
            self.tail = node.prev

        node.prev = None
        node.next = None

    def _add_to_head(self, node: Node) -> None:
        """Ajoute node en tête """
        node.prev = None
        node.next = self.head

        if self.head:
            self.head.prev = node
        self.head = node

        if self.tail is None:
            # liste vide avant
            self.tail = node

    def _move_to_head(self, node: Node) -> None:
        """Met node en tête"""
        if node is self.head:
            return
        self._remove_node(node)
        self._add_to_head(node)

    def _pop_tail(self) -> Optional[Node]:
        """Supprime et retourne le node tail """
        if self.tail is None:
            return None
        node = self.tail
        self._remove_node(node)
        return node


    def create(self, key: str) -> list[str]:
        """
        Ecriture:
        - si key existe: la mettre en tête
        - sinon: créer node, l'ajouter en tête
        - si taille > N: supprimer M clés en queue
        Retourne la liste des clés supprimées (évictions).
        """
        evicted: list[str] = []

        if key in self.map:
            self._move_to_head(self.map[key])
        else:
            node = Node(key=key)
            self.map[key] = node
            self._add_to_head(node)

        # Eviction si dépasse N
        while len(self.map) > self.N and len(evicted) < self.M:
            old = self._pop_tail()
            if old is None:
                break
            del self.map[old.key]
            evicted.append(old.key)

        return evicted

    def read(self, key: str) -> bool:
        """
        Lecture:
        - si key existe: la mettre en tête et retourner True
        - sinon: False
        """
        node = self.map.get(key)
        if node is None:
            return False
        self._move_to_head(node)
        return True

    def delete(self, key: str) -> bool:
        """
        Suppression:
        - si key existe: retirer de la liste + dict, True
        - sinon: False
        """
        node = self.map.get(key)
        if node is None:
            return False
        self._remove_node(node)
        del self.map[key]
        return True

    def keys(self) -> list[str]:
        """Retourne l'ordre MRU -> LRU."""
        out = []
        cur = self.head
        while cur:
            out.append(cur.key)
            cur = cur.next
        return out
