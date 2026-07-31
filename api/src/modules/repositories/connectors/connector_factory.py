from src.modules.repositories.enums.repository_source import RepositorySource
from src.modules.repositories.connectors.bitbucket_connector import (
    BitbucketConnector,
)
from src.modules.repositories.connectors.github_connector import (
    GitHubConnector,
)
from src.modules.repositories.connectors.gitlab_connector import (
    GitLabConnector,
)
from src.modules.repositories.connectors.local_connector import (
    LocalConnector,
)
from src.modules.repositories.connectors.zip_connector import (
    ZipConnector,
)


class ConnectorFactory:

    @staticmethod
    def get(source_type: RepositorySource):

        mapping = {
            RepositorySource.GITHUB: GitHubConnector(),
            RepositorySource.GITLAB: GitLabConnector(),
            RepositorySource.BITBUCKET: BitbucketConnector(),
            RepositorySource.ZIP: ZipConnector(),
            RepositorySource.LOCAL: LocalConnector(),
        }

        return mapping[source_type]