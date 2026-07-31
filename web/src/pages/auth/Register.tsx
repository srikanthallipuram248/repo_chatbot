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
  CheckCircle2,
  LoaderCircle,
} from "lucide-react";

import AuthCard from "../../components/auth/AuthCard";
import Logo from "../../components/auth/Logo";
import AuthHeader from "../../components/auth/AuthHeader";

import Button from "../../components/ui/button";
import Input from "../../components/ui/input";

import {
  authApi,
} from "../../api/authApi";


/* =========================================================
   REGISTER PAGE
========================================================= */

export default function Register() {
  const navigate = useNavigate();


  /* =======================================================
     STATE
  ======================================================= */

  const [
    fullName,
    setFullName,
  ] = useState("");

  const [
    email,
    setEmail,
  ] = useState("");

  const [
    password,
    setPassword,
  ] = useState("");

  const [
    confirmPassword,
    setConfirmPassword,
  ] = useState("");

  const [
    acceptedTerms,
    setAcceptedTerms,
  ] = useState(false);

  const [
    isSubmitting,
    setIsSubmitting,
  ] = useState(false);

  const [
    error,
    setError,
  ] = useState<string | null>(null);

  const [
    successMessage,
    setSuccessMessage,
  ] = useState<string | null>(null);


  /* =======================================================
     CLEAR FORM ERROR
  ======================================================= */

  const clearError = (): void => {
    if (error) {
      setError(null);
    }
  };


  /* =======================================================
     REGISTER
  ======================================================= */

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement>
  ): Promise<void> => {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }


    /* -----------------------------------------------------
       Normalize Input
    ----------------------------------------------------- */

    const normalizedFullName =
      fullName.trim();

    const normalizedEmail = email
      .trim()
      .toLowerCase();


    /* -----------------------------------------------------
       Validation
    ----------------------------------------------------- */

    if (!normalizedFullName) {
      setError(
        "Please enter your full name."
      );

      return;
    }


    if (normalizedFullName.length < 2) {
      setError(
        "Full name must contain at least 2 characters."
      );

      return;
    }


    if (!normalizedEmail) {
      setError(
        "Please enter your email address."
      );

      return;
    }


    if (!isValidEmail(normalizedEmail)) {
      setError(
        "Please enter a valid email address."
      );

      return;
    }


    if (!password) {
      setError(
        "Please create a password."
      );

      return;
    }


    if (password.length < 8) {
      setError(
        "Password must contain at least 8 characters."
      );

      return;
    }


    if (password !== confirmPassword) {
      setError(
        "Passwords do not match."
      );

      return;
    }


    if (!acceptedTerms) {
      setError(
        "Please agree to the Terms & Conditions."
      );

      return;
    }


    /* -----------------------------------------------------
       API Request
    ----------------------------------------------------- */

    setError(null);

    setSuccessMessage(null);

    setIsSubmitting(true);


    try {
      const response =
        await authApi.register({
          full_name: normalizedFullName,
          email: normalizedEmail,
          password,
        });


      setSuccessMessage(
        response.message ||
          "User registered successfully"
      );


      /*
       * Clear sensitive password fields.
       */

      setPassword("");

      setConfirmPassword("");


      /*
       * Navigate to login after showing
       * registration success.
       */

      window.setTimeout(() => {
        navigate(
          "/login",
          {
            replace: true,

            state: {
              registrationSuccess: true,

              email: normalizedEmail,
            },
          }
        );
      }, 1200);
    } catch (requestError) {
      setError(
        getRegisterErrorMessage(
          requestError
        )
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
            Create Your
            <br />
            AI Workspace
          </h1>


          <p className="mt-6 max-w-lg text-lg text-violet-100">
            Join our enterprise AI platform to
            upload documents, chat with AI,
            analyze reports and manage all your
            business knowledge in one place.
          </p>


          <div className="mt-12 space-y-4">

            <FeatureItem>
              Secure Authentication
            </FeatureItem>

            <FeatureItem>
              Enterprise AI Assistant
            </FeatureItem>

            <FeatureItem>
              Document Intelligence
            </FeatureItem>

          </div>

        </div>


        {/* =================================================
            RIGHT SIDE
        ================================================= */}

        <AuthCard>

          <AuthHeader
            title="Create Account 🚀"
            subtitle="Let's get you started"
          />


          {/* =================================================
              ERROR
          ================================================= */}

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


          {/* =================================================
              SUCCESS
          ================================================= */}

          {successMessage && (
            <div
              role="status"
              className="mb-5 flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-4"
            >

              <CheckCircle2
                size={19}
                className="mt-0.5 shrink-0 text-emerald-600"
              />

              <div>

                <p className="text-sm font-semibold text-emerald-800">
                  Account created
                </p>

                <p className="mt-1 text-sm leading-5 text-emerald-700">
                  {successMessage}. Redirecting
                  you to login...
                </p>

              </div>

            </div>
          )}


          {/* =================================================
              REGISTER FORM
          ================================================= */}

          <form
            className="space-y-5"
            onSubmit={handleSubmit}
          >

            <Input
              label="Full Name"
              type="text"
              placeholder="John Doe"
              value={fullName}
              disabled={
                isSubmitting ||
                Boolean(successMessage)
              }
              autoComplete="name"
              onChange={(event) => {
                setFullName(
                  event.target.value
                );

                clearError();
              }}
            />


            <Input
              label="Email"
              type="email"
              placeholder="john@example.com"
              value={email}
              disabled={
                isSubmitting ||
                Boolean(successMessage)
              }
              autoComplete="email"
              onChange={(event) => {
                setEmail(event.target.value);

                clearError();
              }}
            />


            <Input
              label="Password"
              type="password"
              placeholder="Create a password"
              value={password}
              disabled={
                isSubmitting ||
                Boolean(successMessage)
              }
              autoComplete="new-password"
              onChange={(event) => {
                setPassword(
                  event.target.value
                );

                clearError();
              }}
            />


            <Input
              label="Confirm Password"
              type="password"
              placeholder="Confirm password"
              value={confirmPassword}
              disabled={
                isSubmitting ||
                Boolean(successMessage)
              }
              autoComplete="new-password"
              onChange={(event) => {
                setConfirmPassword(
                  event.target.value
                );

                clearError();
              }}
            />


            {/* Terms */}

            <label className="flex cursor-pointer items-start gap-2 text-sm text-gray-600">

              <input
                type="checkbox"
                checked={acceptedTerms}
                disabled={
                  isSubmitting ||
                  Boolean(successMessage)
                }
                onChange={(event) => {
                  setAcceptedTerms(
                    event.target.checked
                  );

                  clearError();
                }}
                className="mt-0.5 rounded border-gray-300"
              />


              <span>
                I agree to the Terms & Conditions
              </span>

            </label>


            {/* Create Account */}

            <Button
              fullWidth
              type="submit"
              disabled={
                isSubmitting ||
                Boolean(successMessage)
              }
            >

              {isSubmitting ? (
                <span className="flex items-center justify-center gap-2">

                  <LoaderCircle
                    size={18}
                    className="animate-spin"
                  />

                  Creating Account...

                </span>
              ) : successMessage ? (
                <span className="flex items-center justify-center gap-2">

                  <CheckCircle2 size={18} />

                  Account Created

                </span>
              ) : (
                "Create Account"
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


          {/* Google Placeholder */}

          <Button
            fullWidth
            variant="outline"
            type="button"
            disabled={
              isSubmitting ||
              Boolean(successMessage)
            }
          >
            Continue with Google
          </Button>


          {/* Login */}

          <div className="mt-8 text-center text-sm">

            <span className="text-gray-500">
              Already have an account?
            </span>

            <Link
              to="/login"
              className="ml-2 font-semibold text-violet-600 hover:underline"
            >
              Login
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
   EMAIL VALIDATION
========================================================= */

function isValidEmail(
  email: string
): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(
    email
  );
}


/* =========================================================
   REGISTER ERROR PARSER
========================================================= */

function getRegisterErrorMessage(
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


    /*
     * FastAPI custom error.
     */

    if (typeof detail === "string") {
      return detail;
    }


    /*
     * FastAPI validation errors.
     */

    if (Array.isArray(detail)) {
      const validationMessages = detail
        .map((item) => {
          if (
            typeof item === "object" &&
            item !== null &&
            "msg" in item &&
            typeof item.msg === "string"
          ) {
            return item.msg;
          }

          return null;
        })
        .filter(
          (
            message
          ): message is string =>
            Boolean(message)
        );


      if (validationMessages.length > 0) {
        return validationMessages.join(
          " "
        );
      }
    }


    if (status === 400) {
      return (
        "Unable to create the account. " +
        "The email may already be registered."
      );
    }


    if (status === 422) {
      return (
        "Please check your registration " +
        "details and try again."
      );
    }


    if (
      status !== undefined &&
      status >= 500
    ) {
      return (
        "The registration server is " +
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
    "Unable to create your account. " +
    "Please try again."
  );
}