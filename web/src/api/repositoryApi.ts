import apiClient from "./apiClient";

export interface CreateRepositoryRequest {
  repositoryUrl: string;

  conversationId: string;

  sourceType?:
    | "github"
    | "gitlab"
    | "bitbucket"
    | "azure"
    | "zip";
}

export interface CreateRepositoryResponse {
  repositoryId: string;
  id: string;
  name: string;
  status: string;
  message?: string;
}

export interface RepositoryStatusResponse {
  repositoryId: string;
  status: string;
  progress: number;
  currentStep: string;
}

/* ===========================================================
   Dashboard Models
=========================================================== */

export interface RepositoryStatistics {
  files: number;
  directories: number;
  lines_of_code: number;
  classes: number;
  functions: number;
  apis: number;
  test_files: number;
  source_files: number;
  config_files: number;
  documentation_files: number;
  empty_files: number;
  total_size_bytes: number;
  average_file_size_bytes: number;
  average_lines_per_file: number;
  largest_file: string | null;
  largest_file_size_bytes: number;
  primary_language: string | null;
  languages: Record<string, number>;
}

export interface RepositoryLanguage {
  language: string;
  files: number;
  percentage: number;
}

export interface RepositoryLanguages {
  total_languages: number;
  primary_language: string | null;
  secondary_language: string | null;
  has_multiple_languages: boolean;
  known_languages: number;
  unknown_files: number;
  languages: RepositoryLanguage[];
}

export interface RepositoryArchitecture {
  architecture: string;
  total_directories: number;
  top_level_directories: string[];
  directory_depth: number;
  largest_directories: Record<string, number>;
  leaf_directories: number;
  average_directory_depth: number;
  has_source_directory: boolean;
  has_test_directory: boolean;
  has_documentation_directory: boolean;
  has_configuration_directory: boolean;
}

export interface RepositoryHealth {
  health_score: number;
  documentation_files: number;
  documentation_coverage: number;
  todo_count: number;
  large_files: number;
  empty_files: number;
  source_files: number;
  documented_source_files: number;
  config_files: number;
  has_readme: boolean;
  has_license: boolean;
  has_ci: boolean;
  hidden_files: number;
}

export interface RepositoryDashboardResponse {
  repository: {
    id: string;
    name: string;
    branch?: string;
    status: string;
    source: string;
    url?: string;
  };

  summary?: string;

  statistics: RepositoryStatistics;

  languages: RepositoryLanguages;

  frameworks: Record<string, unknown>;

  architecture: RepositoryArchitecture;

  dependencies: Record<string, unknown>;

  health: RepositoryHealth;

  files: {
    count: number;
  };
}

class RepositoryApi {
  async createRepository(
    request: CreateRepositoryRequest,
  ): Promise<CreateRepositoryResponse> {
    const payload: Record<string, unknown> = {
      source_url: request.repositoryUrl,
      conversation_id: request.conversationId,
    };

    if (request.sourceType) {
      payload.source_type = request.sourceType;
    }

    const response = await apiClient.post(
      "/repositories",
      payload,
    );

    const data = response.data.data ?? response.data;

    return {
      id: data.id,
      repositoryId:
        data.repositoryId ??
        data.repository_id ??
        data.id,
      name: data.name,
      status: data.status,
      message: response.data.message,
    };
  }

  async getRepositoryStatus(
    repositoryId: string,
  ): Promise<RepositoryStatusResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/status`,
    );

    const data = response.data.data ?? response.data;

    return {
      repositoryId:
        data.repositoryId ??
        data.repository_id ??
        repositoryId,

      status: data.status,

      progress: data.progress ?? 0,

      currentStep:
        data.currentStep ??
        data.current_step ??
        "",
    };
  }

  async getRepositoryDashboard(
    repositoryId: string,
  ): Promise<RepositoryDashboardResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/dashboard`,
    );

    const data = response.data.data ?? response.data;

    return {
      repository: data.repository,

      summary: data.summary,

      statistics: data.statistics,

      languages: data.languages,

      frameworks: data.frameworks ?? {},

      architecture: data.architecture,

      dependencies: data.dependencies ?? {},

      health: data.health,

      files: data.files,
    };
  }
}

export default new RepositoryApi();