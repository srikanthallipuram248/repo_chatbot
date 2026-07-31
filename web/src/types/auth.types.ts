/* =========================================================
   REGISTER REQUEST
========================================================= */

export interface RegisterRequest {
  full_name: string;

  email: string;

  password: string;
}


/* =========================================================
   REGISTER RESPONSE
========================================================= */

export interface RegisterResponse {
  message: string;
}

export interface ApiResponse<T> {
  message: string;
  data: T;
}


/* =========================================================
   LOGIN REQUEST
========================================================= */

export interface LoginRequest {
  email: string;

  password: string;
}


/* =========================================================
   AUTH TOKENS
========================================================= */

export interface AuthTokens {
  access_token: string;

  refresh_token: string;

  token_type: string;
}


/* =========================================================
   REFRESH REQUEST
========================================================= */

export interface RefreshTokenRequest {
  refresh_token: string;
}


/* =========================================================
   REFRESH RESPONSE
========================================================= */

export interface RefreshTokenResponse {
  access_token: string;

  refresh_token?: string;

  token_type: string;
}


/* =========================================================
   AUTH USER
========================================================= */

export interface AuthUser {
  id: number;

  full_name: string;

  email: string;
}


/* =========================================================
   AUTH STATE
========================================================= */

export interface AuthState {
  user: AuthUser | null;

  isAuthenticated: boolean;

  isInitializing: boolean;
}


/* =========================================================
   AUTH ERROR RESPONSE
========================================================= */

export interface AuthErrorResponse {
  detail?:
    | string
    | Array<{
        loc?: Array<string | number>;

        msg?: string;

        type?: string;
      }>;
}