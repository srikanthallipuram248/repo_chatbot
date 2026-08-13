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
  BarChart3,
  BrainCircuit,
  Eye,
  EyeOff,
  LoaderCircle,
  LockKeyhole,
  Mail,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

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
    showPassword,
    setShowPassword,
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
    event: FormEvent<HTMLFormElement>,
  ): Promise<void> => {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    const normalizedEmail =
      email.trim().toLowerCase();

    if (!normalizedEmail) {
      setError(
        "Please enter your email address.",
      );

      return;
    }

    if (!password) {
      setError(
        "Please enter your password.",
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
       * Existing remember-me behavior.
       */

      if (rememberMe) {
        localStorage.setItem(
          "remember_me",
          "true",
        );
      } else {
        localStorage.removeItem(
          "remember_me",
        );
      }

      navigate(
        "/chat",
        {
          replace: true,
        },
      );
    } catch (requestError) {
      setError(
        getLoginErrorMessage(
          requestError,
        ),
      );
    } finally {
      setIsSubmitting(false);
    }
  };


  /* =======================================================
     RENDER
  ======================================================= */

  return (
    <div
      className="
        relative
        h-[100dvh]
        min-h-0
        w-full
        overflow-hidden
        bg-[#180204]
        text-white
      "
    >

      {/* =====================================================
          BACKGROUND
      ===================================================== */}

      <div
        className="
          pointer-events-none
          absolute
          inset-0
          overflow-hidden
        "
      >

        {/* Main red glow */}

        <div
          className="
            absolute
            -left-40
            -top-40
            h-[min(600px,60vw)]
            w-[min(600px,60vw)]
            rounded-full
            bg-red-700/30
            blur-[140px]
          "
        />

        <div
          className="
            absolute
            -right-40
            top-10
            h-[min(700px,65vw)]
            w-[min(700px,65vw)]
            rounded-full
            bg-red-600/20
            blur-[160px]
          "
        />

        <div
          className="
            absolute
            bottom-[-300px]
            left-[20%]
            h-[600px]
            w-[900px]
            rounded-full
            bg-red-700/20
            blur-[140px]
          "
        />

        {/* Decorative dots */}

        <div
          className="
            absolute
            right-8
            top-8
            opacity-30
            sm:right-12
            sm:top-12
          "
        >
          <DotPattern />
        </div>

        {/* Decorative hexagon */}

        <div
          className="
            absolute
            left-[42%]
            top-[18%]
            hidden
            opacity-20
            lg:block
          "
        >
          <HexagonDecoration />
        </div>

        {/* Bottom waves */}

        <div
          className="
            absolute
            bottom-0
            left-0
            right-0
            h-48
            overflow-hidden
            opacity-40
            sm:h-64
          "
        >

          <div
            className="
              absolute
              bottom-[-180px]
              left-[-10%]
              h-80
              w-[120%]
              rotate-[-8deg]
              rounded-[50%]
              border-t
              border-red-500/50
            "
          />

          <div
            className="
              absolute
              bottom-[-210px]
              left-[-10%]
              h-80
              w-[120%]
              rotate-[-8deg]
              rounded-[50%]
              border-t
              border-red-500/30
            "
          />

          <div
            className="
              absolute
              bottom-[-240px]
              left-[-10%]
              h-80
              w-[120%]
              rotate-[-8deg]
              rounded-[50%]
              border-t
              border-red-500/20
            "
          />

        </div>

      </div>


      {/* =====================================================
          MAIN LAYOUT

          IMPORTANT:
          h-full + overflow-hidden prevents page scrolling.
      ===================================================== */}

      <div
        className="
          relative
          z-10
          mx-auto
          flex
          h-full
          w-full
          max-w-[1600px]
          overflow-hidden
        "
      >

        {/* ===================================================
            LEFT BRANDING
        =================================================== */}

        <section
          className="
            hidden
            h-full
            w-[52%]
            flex-col
            justify-between
            overflow-hidden
            px-8
            py-6
            lg:flex
            xl:px-12
            2xl:px-14
          "
        >

          {/* =================================================
              LOGO
          ================================================= */}

          <div
            className="
              flex
              shrink-0
              items-center
              gap-4
            "
          >

            <div
              className="
                flex
                h-14
                w-14
                items-center
                justify-center
                rounded-2xl
                bg-gradient-to-br
                from-red-400
                via-red-600
                to-red-800
                shadow-[0_10px_40px_rgba(239,68,68,0.35)]
              "
            >
              <span
                className="
                  text-2xl
                  font-black
                "
              >
                AI
              </span>
            </div>

            <div>

              <h2
                className="
                  text-xl
                  font-bold
                  tracking-tight
                  xl:text-2xl
                "
              >
                AI Chatbot
              </h2>

              <p
                className="
                  text-xs
                  text-red-100/70
                  xl:text-sm
                "
              >
                Enterprise Assistant
              </p>

            </div>

          </div>


          {/* =================================================
              HERO
          ================================================= */}

          <div
            className="
              max-w-2xl
              flex-1
              content-center
            "
          >

            {/* Badge */}

            <div
              className="
                inline-flex
                items-center
                gap-2
                rounded-full
                border
                border-red-500/40
                bg-red-500/10
                px-4
                py-2
                text-xs
                font-medium
                text-red-50
                shadow-[0_0_30px_rgba(239,68,68,0.08)]
                xl:px-5
                xl:py-2.5
                xl:text-sm
              "
            >

              <Sparkles
                size={16}
                className="text-red-300"
              />

              Your Intelligent Enterprise Partner

            </div>


            {/* Heading */}

            <h1
              className="
                mt-5
                text-[clamp(2.5rem,4.5vw,4.8rem)]
                font-black
                leading-[1.02]
                tracking-[-0.04em]
                xl:mt-7
              "
            >

              Welcome to

              <br />

              <span
                className="
                  bg-gradient-to-r
                  from-red-300
                  via-red-500
                  to-red-700
                  bg-clip-text
                  text-transparent
                "
              >
                AI Workspace
              </span>

            </h1>


            {/* Description */}

            <p
              className="
                mt-4
                max-w-xl
                text-[clamp(0.85rem,1.15vw,1.1rem)]
                leading-6
                text-red-50/75
                xl:mt-5
                xl:leading-7
              "
            >
              Upload documents, ask questions,
              generate reports, analyze business
              data and chat with AI using your
              enterprise knowledge base.
            </p>


            {/* =================================================
                FEATURE CARDS
            ================================================= */}

            <div
              className="
                mt-6
                grid
                grid-cols-3
                gap-2
                xl:mt-8
                xl:gap-3
              "
            >

              <FeatureCard
                icon={
                  <ShieldCheck
                    size={25}
                  />
                }
                title="Secure Authentication"
                description="Enterprise-grade security & data protection"
              />

              <FeatureCard
                icon={
                  <BrainCircuit
                    size={25}
                  />
                }
                title="Enterprise AI Assistant"
                description="Powered by advanced AI models"
              />

              <FeatureCard
                icon={
                  <BarChart3
                    size={25}
                  />
                }
                title="Real-time Analytics"
                description="Insights and analytics in real-time"
              />

            </div>

          </div>


          {/* =================================================
              TRUST FOOTER
          ================================================= */}

          <div
            className="
              flex
              shrink-0
              items-center
              gap-3
              text-xs
              text-red-100/60
              xl:gap-5
              xl:text-sm
            "
          >

            <div
              className="
                h-px
                w-12
                bg-red-500/30
                xl:w-20
              "
            />

            <ShieldCheck
              size={17}
              className="text-red-300"
            />

            <span>
              Trusted by enterprises worldwide
            </span>

            <div
              className="
                h-px
                w-12
                bg-red-500/30
                xl:w-20
              "
            />

          </div>

        </section>


        {/* ===================================================
            RIGHT LOGIN
        =================================================== */}

        <section
          className="
            flex
            h-full
            w-full
            items-center
            justify-center
            overflow-hidden
            px-3
            py-3
            sm:px-5
            sm:py-4
            lg:w-[48%]
            lg:px-7
            xl:px-10
            2xl:px-14
          "
        >

          {/* =================================================
              LOGIN CARD

              max-h-full ensures it never exceeds viewport.
          ================================================= */}

          <div
            className="
              flex
              max-h-full
              w-full
              max-w-[650px]
              flex-col
              overflow-hidden
              rounded-[22px]
              border
              border-red-500/40
              bg-[#250507]/85
              p-5
              shadow-[0_25px_100px_rgba(0,0,0,0.55)]
              backdrop-blur-2xl
              sm:rounded-[26px]
              sm:p-7
              md:p-8
              xl:p-9
            "
          >

            {/* =================================================
                MOBILE LOGO
            ================================================= */}

            <div
              className="
                mb-4
                flex
                shrink-0
                items-center
                gap-3
                lg:hidden
              "
            >

              <div
                className="
                  flex
                  h-10
                  w-10
                  items-center
                  justify-center
                  rounded-xl
                  bg-gradient-to-br
                  from-red-400
                  to-red-700
                "
              >
                <span
                  className="
                    text-lg
                    font-black
                  "
                >
                  AI
                </span>
              </div>

              <div>

                <p
                  className="
                    text-sm
                    font-bold
                  "
                >
                  AI Chatbot
                </p>

                <p
                  className="
                    text-[10px]
                    text-red-100/60
                  "
                >
                  Enterprise Assistant
                </p>

              </div>

            </div>


            {/* =================================================
                HEADER
            ================================================= */}

            <div
              className="
                mb-5
                shrink-0
                sm:mb-6
                md:mb-7
              "
            >

              <h2
                className="
                  text-2xl
                  font-bold
                  tracking-tight
                  sm:text-3xl
                  md:text-4xl
                "
              >
                Welcome Back 👋
              </h2>

              <p
                className="
                  mt-1.5
                  text-sm
                  text-red-100/60
                  sm:text-base
                "
              >
                Sign in to continue
              </p>

            </div>


            {/* =================================================
                ERROR
            ================================================= */}

            {error && (
              <div
                role="alert"
                className="
                  mb-4
                  flex
                  shrink-0
                  items-start
                  gap-2.5
                  rounded-xl
                  border
                  border-red-400/40
                  bg-red-500/10
                  p-3
                  sm:mb-5
                  sm:p-4
                "
              >

                <AlertCircle
                  size={18}
                  className="
                    mt-0.5
                    shrink-0
                    text-red-400
                  "
                />

                <p
                  className="
                    text-xs
                    leading-5
                    text-red-100
                    sm:text-sm
                  "
                >
                  {error}
                </p>

              </div>
            )}


            {/* =================================================
                FORM
            ================================================= */}

            <form
              className="
                shrink-0
                space-y-4
                sm:space-y-5
              "
              onSubmit={handleSubmit}
            >

              {/* =================================================
                  EMAIL
              ================================================= */}

              <div>

                <label
                  htmlFor="login-email"
                  className="
                    mb-1.5
                    block
                    text-xs
                    font-medium
                    text-white
                    sm:mb-2
                    sm:text-sm
                  "
                >
                  Email
                </label>

                <div
                  className="
                    relative
                  "
                >

                  <Mail
                    size={18}
                    className="
                      pointer-events-none
                      absolute
                      left-4
                      top-1/2
                      -translate-y-1/2
                      text-red-400
                    "
                  />

                  <input
                    id="login-email"
                    type="email"
                    placeholder="john@example.com"
                    value={email}
                    onChange={(event) => {
                      setEmail(
                        event.target.value,
                      );

                      if (error) {
                        setError(null);
                      }
                    }}
                    disabled={isSubmitting}
                    autoComplete="email"
                    className="
                      h-12
                      w-full
                      rounded-xl
                      border
                      border-red-500/50
                      bg-black/20
                      pl-12
                      pr-4
                      text-sm
                      text-white
                      outline-none
                      placeholder:text-red-100/40
                      transition
                      focus:border-red-400
                      focus:bg-black/30
                      focus:ring-2
                      focus:ring-red-500/20
                      disabled:cursor-not-allowed
                      disabled:opacity-60
                      sm:h-14
                      sm:text-base
                    "
                  />

                </div>

              </div>


              {/* =================================================
                  PASSWORD
              ================================================= */}

              <div>

                <label
                  htmlFor="login-password"
                  className="
                    mb-1.5
                    block
                    text-xs
                    font-medium
                    text-white
                    sm:mb-2
                    sm:text-sm
                  "
                >
                  Password
                </label>

                <div
                  className="
                    relative
                  "
                >

                  <LockKeyhole
                    size={18}
                    className="
                      pointer-events-none
                      absolute
                      left-4
                      top-1/2
                      -translate-y-1/2
                      text-red-400
                    "
                  />

                  <input
                    id="login-password"
                    type={
                      showPassword
                        ? "text"
                        : "password"
                    }
                    placeholder="Enter password"
                    value={password}
                    onChange={(event) => {
                      setPassword(
                        event.target.value,
                      );

                      if (error) {
                        setError(null);
                      }
                    }}
                    disabled={isSubmitting}
                    autoComplete="current-password"
                    className="
                      h-12
                      w-full
                      rounded-xl
                      border
                      border-red-500/50
                      bg-black/20
                      pl-12
                      pr-12
                      text-sm
                      text-white
                      outline-none
                      placeholder:text-red-100/40
                      transition
                      focus:border-red-400
                      focus:bg-black/30
                      focus:ring-2
                      focus:ring-red-500/20
                      disabled:cursor-not-allowed
                      disabled:opacity-60
                      sm:h-14
                      sm:text-base
                    "
                  />

                  <button
                    type="button"
                    aria-label={
                      showPassword
                        ? "Hide password"
                        : "Show password"
                    }
                    onClick={() =>
                      setShowPassword(
                        (value) => !value,
                      )
                    }
                    disabled={isSubmitting}
                    className="
                      absolute
                      right-2
                      top-1/2
                      -translate-y-1/2
                      rounded-lg
                      p-2
                      text-red-100/50
                      transition
                      hover:bg-red-500/10
                      hover:text-red-100
                    "
                  >

                    {showPassword ? (
                      <EyeOff
                        size={18}
                      />
                    ) : (
                      <Eye
                        size={18}
                      />
                    )}

                  </button>

                </div>

              </div>


              {/* =================================================
                  REMEMBER + FORGOT
              ================================================= */}

              <div
                className="
                  flex
                  flex-wrap
                  items-center
                  justify-between
                  gap-2
                  text-xs
                  sm:text-sm
                "
              >

                <label
                  htmlFor="remember-me"
                  className="
                    flex
                    cursor-pointer
                    items-center
                    gap-2
                    text-red-50/80
                  "
                >

                  <input
                    id="remember-me"
                    type="checkbox"
                    checked={rememberMe}
                    disabled={isSubmitting}
                    onChange={(event) =>
                      setRememberMe(
                        event.target.checked,
                      )
                    }
                    className="
                      h-4
                      w-4
                      cursor-pointer
                      rounded
                      border-red-500
                      bg-transparent
                      accent-red-600
                    "
                  />

                  Remember Me

                </label>


                <Link
                  to="/forgot-password"
                  className="
                    font-medium
                    text-red-400
                    transition
                    hover:text-red-300
                    hover:underline
                  "
                >
                  Forgot Password?
                </Link>

              </div>


              {/* =================================================
                  SIGN IN
              ================================================= */}

              <button
                type="submit"
                disabled={isSubmitting}
                className="
                  flex
                  h-12
                  w-full
                  items-center
                  justify-center
                  rounded-xl
                  bg-gradient-to-r
                  from-red-500
                  via-red-600
                  to-red-700
                  text-base
                  font-bold
                  text-white
                  shadow-[0_10px_35px_rgba(220,38,38,0.28)]
                  transition
                  duration-200
                  hover:from-red-400
                  hover:via-red-500
                  hover:to-red-600
                  hover:shadow-[0_12px_45px_rgba(220,38,38,0.38)]
                  active:scale-[0.99]
                  disabled:cursor-not-allowed
                  disabled:opacity-60
                  disabled:hover:shadow-none
                  sm:h-14
                  sm:text-lg
                "
              >

                {isSubmitting ? (
                  <span
                    className="
                      flex
                      items-center
                      gap-2
                    "
                  >

                    <LoaderCircle
                      size={19}
                      className="animate-spin"
                    />

                    Signing In...

                  </span>
                ) : (
                  "Sign In"
                )}

              </button>

            </form>


            {/* =================================================
                DIVIDER
            ================================================= */}

            <div
              className="
                my-4
                flex
                shrink-0
                items-center
                sm:my-5
                md:my-6
              "
            >

              <div
                className="
                  h-px
                  flex-1
                  bg-red-500/20
                "
              />

              <span
                className="
                  mx-4
                  text-xs
                  font-medium
                  text-red-100/40
                  sm:text-sm
                "
              >
                OR
              </span>

              <div
                className="
                  h-px
                  flex-1
                  bg-red-500/20
                "
              />

            </div>


            {/* =================================================
                GOOGLE
            ================================================= */}

            <button
              type="button"
              disabled={isSubmitting}
              className="
                flex
                h-12
                w-full
                shrink-0
                items-center
                justify-center
                gap-3
                rounded-xl
                border
                border-gray-200
                bg-white
                text-sm
                font-semibold
                text-gray-800
                shadow-sm
                transition
                hover:bg-gray-50
                disabled:cursor-not-allowed
                disabled:opacity-60
                sm:h-14
                sm:text-base
              "
            >

              <GoogleIcon />

              Continue with Google

            </button>


            {/* =================================================
                REGISTER
            ================================================= */}

            <div
              className="
                mt-4
                shrink-0
                text-center
                text-xs
                sm:mt-6
                sm:text-sm
              "
            >

              <span
                className="
                  text-red-100/50
                "
              >
                Don't have an account?
              </span>

              <Link
                to="/register"
                className="
                  ml-2
                  font-semibold
                  text-red-400
                  transition
                  hover:text-red-300
                  hover:underline
                "
              >
                Register
              </Link>

            </div>

          </div>

        </section>

      </div>

    </div>
  );
}


/* =========================================================
   FEATURE CARD
========================================================= */

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
}


function FeatureCard({
  icon,
  title,
  description,
}: FeatureCardProps) {
  return (
    <div
      className="
        min-h-[145px]
        rounded-xl
        border
        border-red-500/25
        bg-black/15
        p-3
        backdrop-blur-sm
        transition
        duration-200
        hover:border-red-400/40
        hover:bg-red-500/5
        xl:min-h-[165px]
        xl:rounded-2xl
        xl:p-4
      "
    >

      <div
        className="
          mb-3
          flex
          h-10
          w-10
          items-center
          justify-center
          rounded-full
          bg-gradient-to-br
          from-red-400
          to-red-700
          text-white
          shadow-[0_8px_25px_rgba(239,68,68,0.25)]
          xl:h-12
          xl:w-12
        "
      >
        {icon}
      </div>

      <h3
        className="
          text-[11px]
          font-bold
          leading-4
          xl:text-sm
          xl:leading-5
        "
      >
        {title}
      </h3>

      <p
        className="
          mt-1.5
          text-[9px]
          leading-4
          text-red-100/55
          xl:text-xs
          xl:leading-5
        "
      >
        {description}
      </p>

    </div>
  );
}


/* =========================================================
   DOT PATTERN
========================================================= */

function DotPattern() {
  return (
    <div
      className="
        grid
        grid-cols-8
        gap-2.5
      "
    >

      {Array.from({
        length: 64,
      }).map((_, index) => (
        <span
          key={index}
          className="
            h-1
            w-1
            rounded-full
            bg-red-400
          "
        />
      ))}

    </div>
  );
}


/* =========================================================
   HEXAGON DECORATION
========================================================= */

function HexagonDecoration() {
  return (
    <div
      className="
        h-16
        w-16
        border
        border-red-500/40
      "
      style={{
        clipPath:
          "polygon(50% 0%, 93% 25%, 93% 75%, 50% 100%, 7% 75%, 7% 25%)",
      }}
    />
  );
}


/* =========================================================
   GOOGLE ICON
========================================================= */

function GoogleIcon() {
  return (
    <svg
      width="21"
      height="21"
      viewBox="0 0 24 24"
      aria-hidden="true"
    >

      <path
        fill="#4285F4"
        d="M21.35 12.23c0-.71-.06-1.4-.18-2.06H12v3.9h5.22a4.46 4.46 0 0 1-1.94 2.93v2.43h3.14c1.84-1.69 2.93-4.18 2.93-7.2Z"
      />

      <path
        fill="#34A853"
        d="M12 21.75c2.63 0 4.84-.87 6.45-2.35l-3.14-2.43c-.87.58-1.98.92-3.31.92-2.54 0-4.69-1.72-5.46-4.03H3.3v2.5A9.75 9.75 0 0 0 12 21.75Z"
      />

      <path
        fill="#FBBC05"
        d="M6.54 13.86A5.86 5.86 0 0 1 6.23 12c0-.64.11-1.26.31-1.86v-2.5H3.3A9.74 9.74 0 0 0 2.25 12c0 1.57.38 3.06 1.05 4.36l3.24-2.5Z"
      />

      <path
        fill="#EA4335"
        d="M12 6.11c1.43 0 2.71.49 3.72 1.45l2.79-2.79C16.84 3.2 14.63 2.25 12 2.25A9.75 9.75 0 0 0 3.3 7.64l3.24 2.5C7.31 7.83 9.46 6.11 12 6.11Z"
      />

    </svg>
  );
}


/* =========================================================
   LOGIN ERROR PARSER
========================================================= */

function getLoginErrorMessage(
  error: unknown,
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

    if (
      typeof detail ===
      "string"
    ) {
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