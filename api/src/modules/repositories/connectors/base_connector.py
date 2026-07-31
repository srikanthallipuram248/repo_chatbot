from abc import ABC, abstractmethod


class BaseRepositoryConnector(ABC):

    @abstractmethod
    def fetch(
        self,
        source: str,
        repository_id: str,
    ) -> str:
        """
        Download, clone or prepare repository.

        Returns:
            Local repository path
        """
        raise NotImplementedError