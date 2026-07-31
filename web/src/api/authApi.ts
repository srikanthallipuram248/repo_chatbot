import apiClient, {
  setAccessToken,
  removeAccessToken,
} from "./apiClient";

import type {
  LoginRequest,
  RegisterRequest,
  RegisterResponse,
  AuthTokens,
  RefreshTokenResponse,
  ApiResponse,
} from "../types/auth.types";

const REFRESH_TOKEN_KEY = "refresh_token";

/* =========================================================
   REFRESH TOKEN STORAGE
========================================================= */

export const getRefreshToken = (): string | null => {
  return localStorage.getItem(REFRESH_TOKEN_KEY);
};

export const setRefreshToken = (
  token: string
): void => {
  localStorage.setItem(
    REFRESH_TOKEN_KEY,
    token
  );
};

export const removeRefreshToken = (): void => {
  localStorage.removeItem(
    REFRESH_TOKEN_KEY
  );
};

/* =========================================================
   REGISTER
========================================================= */

export const register = async (
  payload: RegisterRequest
): Promise<RegisterResponse> => {
  const response =
    await apiClient.post<RegisterResponse>(
      "/auth/register",
      payload
    );

  return response.data;
};

/* =========================================================
   LOGIN
========================================================= */

export const login = async (
  payload: LoginRequest
): Promise<AuthTokens> => {
  const response =
    await apiClient.post<ApiResponse<AuthTokens>>(
      "/auth/login",
      payload
    );

  const tokens = response.data.data;

  setAccessToken(tokens.access_token);

  if (tokens.refresh_token) {
    setRefreshToken(tokens.refresh_token);
  }

  return tokens;
};

/* =========================================================
   REFRESH ACCESS TOKEN
========================================================= */

export const refreshAccessToken =
  async (): Promise<RefreshTokenResponse> => {
    const refreshToken =
      getRefreshToken();

    if (!refreshToken) {
      throw new Error(
        "Refresh token not found."
      );
    }

    const response =
      await apiClient.post<
        ApiResponse<RefreshTokenResponse>
      >(
        "/auth/refresh",
        {
          refresh_token: refreshToken,
        }
      );

    const tokens = response.data.data;

    setAccessToken(tokens.access_token);

    if (tokens.refresh_token) {
      setRefreshToken(tokens.refresh_token);
    }

    return tokens;
  };

/* =========================================================
   LOGOUT
========================================================= */

export const logout = (): void => {
  removeAccessToken();
  removeRefreshToken();
};

/* =========================================================
   AUTH API
========================================================= */

export const authApi = {
  register,
  login,
  logout,
  refreshAccessToken,
};

export default authApi;