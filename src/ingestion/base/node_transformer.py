from abc import ABC, abstractmethod
from typing import List

from llama_index.core.schema import BaseNode, TransformComponent

class BaseNodeTransformer(TransformComponent, ABC):
    """ Base class for custom Llama Index node transformations."""

    @abstractmethod
    def __call__(self, nodes: List[BaseNode], **kwargs) -> List[BaseNode]:
        """Transform a list of nodes and return modified nodes."""
        raise NotImplementedError

