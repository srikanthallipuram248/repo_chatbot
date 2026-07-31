import axios, {
  type AxiosError,
  type InternalAxiosRequestConfig,
} from "axios";

/* =========================================================
   API CONFIGURATION
========================================================= */

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";


/* =========================================================
   TOKEN STORAGE
========================================================= */

const ACCESS_TOKEN_KEY = "access_token";


export const getAccessToken = (): string | null => {
  return localStorage.getItem(ACCESS_TOKEN_KEY);
};


export const setAccessToken = (
  token: string
): void => {
  localStorage.setItem(
    ACCESS_TOKEN_KEY,
    token
  );
};


export const removeAccessToken = (): void => {
  localStorage.removeItem(
    ACCESS_TOKEN_KEY
  );
};


/* =========================================================
   AXIOS CLIENT
========================================================= */

const apiClient = axios.create({
  baseURL: API_BASE_URL,

  timeout: 60_000,

  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});


/* =========================================================
   REQUEST INTERCEPTOR
========================================================= */

apiClient.interceptors.request.use(
  (
    config: InternalAxiosRequestConfig
  ) => {
    const accessToken = getAccessToken();

    if (accessToken) {
      config.headers.Authorization =
        `Bearer ${accessToken}`;
    }

    return config;
  },

  (error: AxiosError) => {
    return Promise.reject(error);
  }
);


/* =========================================================
   RESPONSE INTERCEPTOR
========================================================= */

apiClient.interceptors.response.use(
  (response) => {
    return response;
  },

  (error: AxiosError) => {
    const status = error.response?.status;

    /* -----------------------------------------------------
       Unauthorized
    ----------------------------------------------------- */

    if (status === 401) {
      removeAccessToken();

      window.dispatchEvent(
        new CustomEvent(
          "auth:unauthorized"
        )
      );
    }

    /* -----------------------------------------------------
       Forbidden
    ----------------------------------------------------- */

    if (status === 403) {
      window.dispatchEvent(
        new CustomEvent(
          "auth:forbidden"
        )
      );
    }

    /* -----------------------------------------------------
       Server Error
    ----------------------------------------------------- */

    if (
      status !== undefined &&
      status >= 500
    ) {
      window.dispatchEvent(
        new CustomEvent(
          "api:server-error",
          {
            detail: {
              status,
            },
          }
        )
      );
    }

    return Promise.reject(error);
  }
);


export default apiClient;