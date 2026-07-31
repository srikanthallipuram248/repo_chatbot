import {
  useState,
  type FormEvent,
} from "react";

import {
  Link,
  useNavigate,
} from "react-router-dom";

import {
  AlertCircle,
  LoaderCircle,
} from "lucide-react";

import AuthCard from "../../components/auth/AuthCard";
import AuthHeader from "../../components/auth/AuthHeader";
import Logo from "../../components/auth/Logo";

import Button from "../../components/ui/button";
import Input from "../../components/ui/input";

import {
  authApi,
} from "../../api/authApi";


/* =========================================================
   LOGIN PAGE
========================================================= */

export default function Login() {
  const navigate = useNavigate();


  /* =======================================================
     STATE
  ======================================================= */

  const [
    email,
    setEmail,
  ] = useState("");

  const [
    password,
    setPassword,
  ] = useState("");

  const [
    rememberMe,
    setRememberMe,
  ] = useState(false);

  const [
    isSubmitting,
    setIsSubmitting,
  ] = useState(false);

  const [
    error,
    setError,
  ] = useState<string | null>(null);


  /* =======================================================
     LOGIN
  ======================================================= */

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement>
  ): Promise<void> => {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    const normalizedEmail = email
      .trim()
      .toLowerCase();

    if (!normalizedEmail) {
      setError(
        "Please enter your email address."
      );

      return;
    }

    if (!password) {
      setError(
        "Please enter your password."
      );

      return;
    }

    setError(null);

    setIsSubmitting(true);

    try {
      await authApi.login({
        email: normalizedEmail,
        password,
      });

      /*
       * rememberMe is kept in the UI for the future
       * persistent-session policy.
       *
       * Current authApi stores tokens in localStorage.
       */

      if (rememberMe) {
        localStorage.setItem(
          "remember_me",
          "true"
        );
      } else {
        localStorage.removeItem(
          "remember_me"
        );
      }

      navigate(
        "/dashboard",
        {
          replace: true,
        }
      );
    } catch (requestError) {
      setError(
        getLoginErrorMessage(requestError)
      );
    } finally {
      setIsSubmitting(false);
    }
  };


  /* =======================================================
     RENDER
  ======================================================= */

  return (
    <div className="min-h-screen bg-gradient-to-br from-violet-700 via-indigo-600 to-purple-700">

      <div className="mx-auto flex min-h-screen max-w-7xl items-center justify-between px-8">

        {/* =================================================
            LEFT SIDE
        ================================================= */}

        <div className="hidden w-1/2 text-white lg:flex lg:flex-col lg:justify-center">

          <Logo />

          <h1 className="mt-16 text-6xl font-bold leading-tight">
            Welcome to
            <br />
            AI Workspace
          </h1>

          <p className="mt-6 max-w-lg text-lg text-violet-100">
            Upload documents, ask questions,
            generate reports, analyze business
            data and chat with AI using your
            enterprise knowledge base.
          </p>


          <div className="mt-12 space-y-4">

            <FeatureItem>
              Secure Authentication
            </FeatureItem>

            <FeatureItem>
              Enterprise AI Assistant
            </FeatureItem>

            <FeatureItem>
              Real-time Analytics
            </FeatureItem>

          </div>

        </div>


        {/* =================================================
            RIGHT SIDE
        ================================================= */}

        <AuthCard>

          <AuthHeader
            title="Welcome Back 👋"
            subtitle="Sign in to continue"
          />


          {/* Login Error */}

          {error && (
            <div
              role="alert"
              className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4"
            >

              <AlertCircle
                size={19}
                className="mt-0.5 shrink-0 text-red-600"
              />

              <p className="text-sm leading-5 text-red-700">
                {error}
              </p>

            </div>
          )}


          {/* Login Form */}

          <form
            className="space-y-5"
            onSubmit={handleSubmit}
          >

            <Input
              label="Email"
              type="email"
              placeholder="john@example.com"
              value={email}
              onChange={(event) => {
                setEmail(event.target.value);

                if (error) {
                  setError(null);
                }
              }}
              disabled={isSubmitting}
              autoComplete="email"
            />


            <Input
              label="Password"
              type="password"
              placeholder="Enter password"
              value={password}
              onChange={(event) => {
                setPassword(
                  event.target.value
                );

                if (error) {
                  setError(null);
                }
              }}
              disabled={isSubmitting}
              autoComplete="current-password"
            />


            <div className="flex items-center justify-between text-sm">

              <label className="flex cursor-pointer items-center gap-2 text-gray-600">

                <input
                  type="checkbox"
                  checked={rememberMe}
                  disabled={isSubmitting}
                  onChange={(event) =>
                    setRememberMe(
                      event.target.checked
                    )
                  }
                  className="rounded border-gray-300"
                />

                Remember Me

              </label>


              <Link
                to="/forgot-password"
                className="font-medium text-violet-600 hover:underline"
              >
                Forgot Password?
              </Link>

            </div>


            <Button
              fullWidth
              type="submit"
              disabled={isSubmitting}
            >

              {isSubmitting ? (
                <span className="flex items-center justify-center gap-2">

                  <LoaderCircle
                    size={18}
                    className="animate-spin"
                  />

                  Signing In...

                </span>
              ) : (
                "Sign In"
              )}

            </Button>

          </form>


          {/* =================================================
              DIVIDER
          ================================================= */}

          <div className="my-6 flex items-center">

            <div className="h-px flex-1 bg-gray-200" />

            <span className="mx-4 text-sm text-gray-400">
              OR
            </span>

            <div className="h-px flex-1 bg-gray-200" />

          </div>


          {/* Google Login Placeholder */}

          <Button
            fullWidth
            variant="outline"
            type="button"
            disabled={isSubmitting}
          >
            Continue with Google
          </Button>


          {/* Register */}

          <div className="mt-8 text-center text-sm">

            <span className="text-gray-500">
              Don't have an account?
            </span>

            <Link
              to="/register"
              className="ml-2 font-semibold text-violet-600 hover:underline"
            >
              Register
            </Link>

          </div>

        </AuthCard>

      </div>

    </div>
  );
}


/* =========================================================
   FEATURE ITEM
========================================================= */

interface FeatureItemProps {
  children: React.ReactNode;
}


function FeatureItem({
  children,
}: FeatureItemProps) {
  return (
    <div className="flex items-center gap-3">

      <div className="h-3 w-3 rounded-full bg-green-400" />

      <span>
        {children}
      </span>

    </div>
  );
}


/* =========================================================
   LOGIN ERROR PARSER
========================================================= */

function getLoginErrorMessage(
  error: unknown
): string {
  if (
    typeof error === "object" &&
    error !== null &&
    "response" in error
  ) {
    const requestError = error as {
      response?: {
        status?: number;

        data?: {
          detail?: unknown;
        };
      };
    };

    const status =
      requestError.response?.status;

    const detail =
      requestError.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (status === 401) {
      return (
        "Invalid email or password. " +
        "Please check your credentials."
      );
    }

    if (status === 422) {
      return (
        "Please enter a valid email " +
        "address and password."
      );
    }

    if (
      status !== undefined &&
      status >= 500
    ) {
      return (
        "The authentication server is " +
        "temporarily unavailable."
      );
    }
  }


  if (
    error instanceof Error &&
    error.message
  ) {
    return error.message;
  }


  return (
    "Unable to sign in. " +
    "Please try again."
  );
}