"""Query preprocessing and expansion for retrieval."""

import logging
from typing import List, Optional
import re

logger = logging.getLogger(__name__)


class QueryProcessor:
    """Processes and expands queries for better retrieval performance.
    
    This class handles:
    - Text normalization (lowercasing, whitespace)
    - Query expansion with synonyms
    - Domain-specific term enhancement
    """

    def __init__(
        self,
        domain: str = "agriculture",
        enable_expansion: bool = True,
    ) -> None:
        """Initialize the query processor.
        
        Args:
            domain: Domain for specialized term processing
            enable_expansion: Whether to enable query expansion
        """
        self.domain = domain
        self.enable_expansion = enable_expansion
        self._domain_synonyms = self._build_domain_synonyms()

    def _build_domain_synonyms(self) -> dict[str, List[str]]:
        """Build domain-specific synonym mappings.
        
        Returns:
            Dictionary mapping terms to their synonyms
        """
        synonyms = {
            # Agricultural terms
            "crop": ["plant", "harvest", "yield", "cultivation"],
            "soil": ["land", "earth", "ground", "dirt"],
            "fertilizer": ["nutrient", "manure", "compost", "fertiliser"],
            "pest": ["insect", "disease", "bug", "pathogen"],
            "irrigation": ["watering", "water", "moisture"],
            "seed": ["germ", "grain", "planting"],
            "organic": ["natural", "chemical-free", "eco-friendly"],
            "natural farming": ["organic farming", "sustainable agriculture", "zero budget farming"],
            "pesticide": ["insecticide", "herbicide", "fungicide", "chemical"],
        }
        return synonyms

    def normalize(self, query: str) -> str:
        """Normalize the query text.
        
        Args:
            query: Raw query string
            
        Returns:
            Normalized query string
        """
        # Remove extra whitespace
        query = re.sub(r'\s+', ' ', query).strip()
        
        # Convert to lowercase for consistency
        query = query.lower()
        
        return query

    def expand(self, query: str) -> str:
        """Expand query with domain-specific synonyms.
        
        Args:
            query: Normalized query string
            
        Returns:
            Expanded query string
        """
        if not self.enable_expansion:
            return query

        expanded_terms = []
        words = query.split()
        
        for word in words:
            expanded_terms.append(word)
            
            # Check for multi-word phrases first
            for phrase, synonyms in self._domain_synonyms.items():
                if phrase in query.lower():
                    for synonym in synonyms[:2]:  # Add top 2 synonyms
                        if synonym not in query.lower():
                            expanded_terms.append(synonym)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_terms = []
        for term in expanded_terms:
            if term not in seen:
                seen.add(term)
                unique_terms.append(term)
        
        return ' '.join(unique_terms)

    def process(self, query: str) -> str:
        """Full query processing pipeline.
        
        Args:
            query: Raw query string
            
        Returns:
            Processed query string
        """
        normalized = self.normalize(query)
        expanded = self.expand(normalized)
        
        logger.debug(
            "Query processed: '%s' -> '%s'",
            query,
            expanded,
        )
        
        return expanded

    def extract_filters(self, query: str) -> dict[str, str]:
        """Extract potential filters from query.
        
        Args:
            query: Query string
            
        Returns:
            Dictionary of filter key-value pairs
        """
        filters = {}
        
        # Example: extract domain-specific filters
        # This can be extended with more sophisticated NLP
        if "organic" in query.lower():
            filters["method"] = "organic"
        if "chemical" in query.lower():
            filters["method"] = "chemical"
        
        return filters
