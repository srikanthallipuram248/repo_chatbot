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
  total_files: number;
  total_directories: number;
  total_lines: number;

  total_classes: number;
  total_functions: number;
  total_apis: number;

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


/* ===========================================================
   Repository Explorer
=========================================================== */

export interface RepositoryTreeNode {
  id: string;
  name: string;
  path: string;
  type: "file" | "directory";
  extension?: string;
  language?: string;
  size?: number;
  hasChildren?: boolean;
  children?: RepositoryTreeNode[];
}

export interface RepositoryTreeResponse {
  repository_id: string;

  tree: RepositoryTreeNode[];

  total_files: number;

  total_directories: number;
}

export interface RepositoryDirectoryResponse {
  children: RepositoryTreeNode[];
}

export interface RepositoryFileResponse {
  repository_id: string;
  path: string;
  filename: string;
  language: string;
  extension: string;
  size: number;
  content: string;
}

export interface RepositorySymbolResponse {
  name: string;
  type: string;
  file: string;
  line: number;
}

export interface RepositoryDependencyResponse {
  source: string;
  target: string;
  dependency_type?: string;
}


export interface RepositoryArchitectureResponse {
  modules: Array<{
    id: string;
    name: string;
    type: string;
    path: string;
    files: number;
  }>;

  directories: Array<{
    name: string;
    path: string;
    files: number;
  }>;

  dependencies: Array<{
    source: string;
    target: string;
    type: string;
  }>;

  statistics: {
    total_files: number;
    total_directories: number;
    languages: Record<string, number>;
    extensions: Record<string, number>;
  };
}

export interface RepositoryDependencyGraphResponse {
  repository_id: string;

  nodes: Array<{
    id: string;
    name: string;
    type: string;
  }>;

  edges: Array<{
    source: string;
    target: string;
    type: string;
    line?: number;
  }>;

  statistics: {
    nodes: number;
    edges: number;
  };
}

export interface RepositorySymbolsResponse {
  repository_id: string;

  total_symbols: number;

  symbols: RepositorySymbolResponse[];
}


export interface RepositoryAIRequest {
  action:
    | "explain_file"
    | "explain_function"
    | "explain_class"
    | "review_code"
    | "generate_docs"
    | "generate_tests"
    | "refactor_code"
    | "search";

  file_path?: string;

  function_name?: string;

  class_name?: string;

  query?: string;

  top_k?: number;
}

export interface RepositoryAIResponse {
  answer: string;
}

export interface RepositorySearchResponse {
  query: string;

  context: string;

  sources: unknown[];

  results: unknown[];

  statistics: {
    retrieved: number;
    reranked: number;
    sources: number;
    average_score: number;
    elapsed_ms: number;
  };
}

export interface RepositorySummary {
  id: string;
  name: string;
  status: string;
}

class RepositoryApi {

  /* Repository Create */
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

  /* Repository Status */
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

  /* Repository Dashboard */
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


  /* Repository Tree */
  async getRepositoryTree(
    repositoryId: string,
  ): Promise<RepositoryTreeResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/tree`,
    );

    return response.data.data ?? response.data;
  }


  /* Repository Directory */
  async getRepositoryDirectory(
    repositoryId: string,
    path = "",
  ): Promise<RepositoryTreeNode[]> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/directory`,
      {
        params: {
          path,
        },
      },
    );

    return response.data.data ?? response.data;
  }

  /* Get Repository Files */
  async getRepositoryFile(
    repositoryId: string,
    path: string,
  ): Promise<RepositoryFileResponse> {

    const response = await apiClient.get(
      `/repositories/${repositoryId}/file`,
      {
        params: {
          path,
        },
      },
    );

    return response.data.data ?? response.data;
  }


  /* Search_Repository */
  async searchRepositorySemantic(
    repositoryId: string,
    query: string,
  ): Promise<RepositorySearchResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/search`,
      {
        params: {
          query,
        },
      },
    );

    return response.data.data ?? response.data;
  }


  /* Repository File Search */
  async searchRepositoryFiles(
    repositoryId: string,
    query: string,
  ): Promise<RepositoryTreeNode[]> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/files/search`,
      {
        params: {
          query,
        },
      },
    );

    return response.data.data ?? response.data;
  }

  /* Repository Architecture */
  async getRepositoryArchitecture(
    repositoryId: string,
  ): Promise<RepositoryArchitectureResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/architecture`,
    );

    return response.data.data ?? response.data;
  }

  /* Repository Dependencies */
  async getRepositoryDependencies(
    repositoryId: string,
  ): Promise<RepositoryDependencyGraphResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/dependencies`,
    );

    return response.data.data ?? response.data;
  }

  /* Repository AI */
  async repositoryAI(
    repositoryId: string,
    request: RepositoryAIRequest,
  ): Promise<RepositoryAIResponse> {

    const response = await apiClient.post(
      `/repositories/${repositoryId}/ai`,
      request,
    );

    return response.data.data ?? response.data;
  }

  /* Delete repo */

  async deleteRepository(
    repositoryId: string,
  ): Promise<void> {

    await apiClient.delete(
      `/repositories/${repositoryId}`,
    );
  }

  /* Repos list */
  async getRepositories(): Promise<RepositorySummary[]> {

    const response = await apiClient.get(
      "/repositories",
    );

    return response.data.data ?? response.data;
  }

  async getRepository(
    repositoryId: string,
  ): Promise<RepositoryDashboardResponse> {

    const response = await apiClient.get(
        `/repositories/${repositoryId}`,
    );

    return response.data.data ?? response.data;
  }

  /* Repository symbols */
  async getRepositorySymbols(
    repositoryId: string,
  ): Promise<RepositorySymbolsResponse> {
    const response = await apiClient.get(
      `/repositories/${repositoryId}/symbols`,
    );

    return response.data.data ?? response.data;
  }





}

export default new RepositoryApi();