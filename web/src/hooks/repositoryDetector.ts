// src/hooks/repositoryDetector.ts

export type RepositorySourceType =
  | "github"
  | "gitlab"
  | "bitbucket"
  | "azure";

export interface RepositoryDetectionResult {
  isRepository: boolean;
  sourceType?: RepositorySourceType;
  repositoryUrl?: string;
}

/**
 * Detect whether the user's message is a supported
 * repository URL.
 */
export function detectRepository(
  message: string
): RepositoryDetectionResult {
  const text = message.trim();

  if (!text) {
    return {
      isRepository: false,
    };
  }

  const githubRegex =
    /^https?:\/\/github\.com\/[^/\s]+\/[^/\s]+\/?$/i;

  const gitlabRegex =
    /^https?:\/\/gitlab\.com\/[^/\s]+\/[^/\s]+\/?$/i;

  const bitbucketRegex =
    /^https?:\/\/bitbucket\.org\/[^/\s]+\/[^/\s]+\/?$/i;

  const azureRegex =
    /^https?:\/\/dev\.azure\.com\/.+/i;

  if (githubRegex.test(text)) {
    return {
      isRepository: true,
      sourceType: "github",
      repositoryUrl: text,
    };
  }

  if (gitlabRegex.test(text)) {
    return {
      isRepository: true,
      sourceType: "gitlab",
      repositoryUrl: text,
    };
  }

  if (bitbucketRegex.test(text)) {
    return {
      isRepository: true,
      sourceType: "bitbucket",
      repositoryUrl: text,
    };
  }

  if (azureRegex.test(text)) {
    return {
      isRepository: true,
      sourceType: "azure",
      repositoryUrl: text,
    };
  }

  return {
    isRepository: false,
  };
}

/**
 * Returns true if the supplied text is a repository URL.
 */
export function isRepositoryUrl(
  message: string
): boolean {
  return detectRepository(message).isRepository;
}

/**
 * Returns the repository source if available.
 */
export function getRepositorySource(
  message: string
): RepositorySourceType | undefined {
  return detectRepository(message).sourceType;
}