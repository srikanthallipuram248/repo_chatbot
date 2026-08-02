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
 * Detect repository URLs anywhere inside the user's message.
 *
 * Examples:
 *
 * ✅ https://github.com/user/repo
 *
 * ✅ Please analyze this repository
 *    https://github.com/user/repo
 *
 * ✅ Explain this repo:
 *    https://github.com/user/repo
 *
 * ✅ Can you review
 *    https://github.com/user/repo
 */
export function detectRepository(
  message: string
): RepositoryDetectionResult {

  if (!message.trim()) {
    return {
      isRepository: false,
    };
  }

  const githubRegex =
    /https?:\/\/github\.com\/[^/\s]+\/[^/\s]+\/?/i;

  const gitlabRegex =
    /https?:\/\/gitlab\.com\/[^/\s]+\/[^/\s]+\/?/i;

  const bitbucketRegex =
    /https?:\/\/bitbucket\.org\/[^/\s]+\/[^/\s]+\/?/i;

  const azureRegex =
    /https?:\/\/dev\.azure\.com\/[^\s]+/i;

  let match = message.match(githubRegex);

  if (match) {
    return {
      isRepository: true,
      sourceType: "github",
      repositoryUrl: match[0],
    };
  }

  match = message.match(gitlabRegex);

  if (match) {
    return {
      isRepository: true,
      sourceType: "gitlab",
      repositoryUrl: match[0],
    };
  }

  match = message.match(bitbucketRegex);

  if (match) {
    return {
      isRepository: true,
      sourceType: "bitbucket",
      repositoryUrl: match[0],
    };
  }

  match = message.match(azureRegex);

  if (match) {
    return {
      isRepository: true,
      sourceType: "azure",
      repositoryUrl: match[0],
    };
  }

  return {
    isRepository: false,
  };
}

/**
 * Returns true if the message contains
 * a supported repository URL.
 */
export function isRepositoryUrl(
  message: string
): boolean {
  return detectRepository(message).isRepository;
}

/**
 * Returns repository source.
 */
export function getRepositorySource(
  message: string
): RepositorySourceType | undefined {
  return detectRepository(message).sourceType;
}

/**
 * Returns only the repository URL.
 */
export function getRepositoryUrl(
  message: string
): string | undefined {
  return detectRepository(message).repositoryUrl;
}