import apiClient from "./apiClient";

export interface CreateRepositoryRequest {
  repositoryUrl: string;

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

  statistics: {
    total_files?: number;
    total_classes?: number;
    total_functions?: number;
    total_lines?: number;
    [key: string]: unknown;
  };

  languages: Record<string, number>;

  frameworks: Record<string, number>;

  architecture: {
    pattern?: string;
    modules?: string[];
    [key: string]: unknown;
  };

  dependencies: {
    packages?: string[];
    [key: string]: unknown;
  };

  health: {
    score?: number;
    issues?: number;
    [key: string]: unknown;
  };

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

      repositoryId: data.repositoryId ?? data.repository_id ?? data.id,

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

      statistics: data.statistics ?? {},

      languages: data.languages ?? {},

      frameworks: data.frameworks ?? {},

      architecture: data.architecture ?? {},

      dependencies: data.dependencies ?? {},

      health: data.health ?? {},

      files: data.files ?? {
        count: 0,
      },
    };
  }
}

export default new RepositoryApi();