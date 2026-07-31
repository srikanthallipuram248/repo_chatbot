// src/api/repositoryApi.ts

import apiClient from "./apiClient";

export interface CreateRepositoryRequest {
  repositoryUrl?: string;
  sourceType: "github" | "gitlab" | "bitbucket" | "azure" | "zip";
  file?: File;
}

export interface CreateRepositoryResponse {
  repositoryId: string;
  name: string;
  status: "queued" | "processing" | "completed" | "failed";
  message: string;
}

export interface RepositoryStatusResponse {
  repositoryId: string;
  status: "queued" | "processing" | "completed" | "failed";
  progress: number;
  currentStep: string;
}

class RepositoryApi {
  /**
   * Create repository analysis
   */
  async createRepository(
    request: CreateRepositoryRequest
  ): Promise<CreateRepositoryResponse> {
    if (request.sourceType === "zip") {
      const formData = new FormData();

      if (request.file) {
        formData.append("file", request.file);
      }

      formData.append("sourceType", request.sourceType);

      const { data } = await apiClient.post(
        "/repositories",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      return data;
    }

    const { data } = await apiClient.post("/repositories", {
      repositoryUrl: request.repositoryUrl,
      sourceType: request.sourceType,
    });

    return data;
  }

  /**
   * Get repository analysis status
   */
  async getRepositoryStatus(
    repositoryId: string
  ): Promise<RepositoryStatusResponse> {
    const { data } = await apiClient.get(
      `/repositories/${repositoryId}/status`
    );

    return data;
  }

  /**
   * Get repository summary
   */
  async getRepositorySummary(repositoryId: string) {
    const { data } = await apiClient.get(
      `/repositories/${repositoryId}/summary`
    );

    return data;
  }

  /**
   * Get visualization data
   */
  async getRepositoryVisualization(repositoryId: string) {
    const { data } = await apiClient.get(
      `/repositories/${repositoryId}/visualization`
    );

    return data;
  }
}

export default new RepositoryApi();