from enum import Enum


class RepositorySource(str, Enum):
    GITHUB = "github"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"
    AZURE_DEVOPS = "azure_devops"
    LOCAL = "local"
    ZIP = "zip"
    UNKNOWN = "unknown"