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
  CheckCircle2,
  Eye,
  EyeOff,
  LoaderCircle,
  LockKeyhole,
  Mail,
  ShieldCheck,
  Sparkles,
  UserRound,
} from "lucide-react";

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
    showPassword,
    setShowPassword,
  ] = useState(false);

  const [
    showConfirmPassword,
    setShowConfirmPassword,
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
     CLEAR ERROR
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
    event: FormEvent<HTMLFormElement>,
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

    const normalizedEmail =
      email.trim().toLowerCase();


    /* -----------------------------------------------------
       Validation
    ----------------------------------------------------- */

    if (!normalizedFullName) {
      setError(
        "Please enter your full name.",
      );

      return;
    }

    if (normalizedFullName.length < 2) {
      setError(
        "Full name must contain at least 2 characters.",
      );

      return;
    }

    if (!normalizedEmail) {
      setError(
        "Please enter your email address.",
      );

      return;
    }

    if (!isValidEmail(normalizedEmail)) {
      setError(
        "Please enter a valid email address.",
      );

      return;
    }

    if (!password) {
      setError(
        "Please create a password.",
      );

      return;
    }

    if (password.length < 8) {
      setError(
        "Password must contain at least 8 characters.",
      );

      return;
    }

    if (password !== confirmPassword) {
      setError(
        "Passwords do not match.",
      );

      return;
    }

    if (!acceptedTerms) {
      setError(
        "Please agree to the Terms & Conditions.",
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
          "User registered successfully",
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
          },
        );
      }, 1200);

    } catch (requestError) {
      setError(
        getRegisterErrorMessage(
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

        <div
          className="
            absolute
            right-8
            top-8
            hidden
            opacity-30
            sm:block
          "
        >
          <DotPattern />
        </div>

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

        {/* Bottom decorative waves */}

        <div
          className="
            absolute
            bottom-0
            left-0
            right-0
            h-40
            overflow-hidden
            opacity-40
            sm:h-56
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

        </div>

      </div>


      {/* =====================================================
          MAIN LAYOUT

          Fixed viewport.
          Prevents document/page scrolling.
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

          {/* Logo */}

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


          {/* Hero */}

          <div
            className="
              max-w-2xl
              flex-1
              content-center
            "
          >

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

              Create Your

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
              Join our enterprise AI platform to
              upload documents, chat with AI,
              analyze reports and manage all your
              business knowledge in one place.
            </p>


            {/* Feature cards */}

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
                title="Document Intelligence"
                description="Analyze and understand your data"
              />

            </div>

          </div>


          {/* Footer */}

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
            RIGHT REGISTER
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
            py-2
            sm:px-5
            sm:py-3
            lg:w-[48%]
            lg:px-7
            xl:px-10
            2xl:px-14
          "
        >

          {/* =================================================
              REGISTER CARD

              Important:
              max-h-full + overflow-hidden
              prevents page scrolling.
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
              p-4
              shadow-[0_25px_100px_rgba(0,0,0,0.55)]
              backdrop-blur-2xl
              sm:rounded-[26px]
              sm:p-6
              md:p-7
              xl:p-8
            "
          >

            {/* Mobile logo */}

            <div
              className="
                mb-3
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
                  h-9
                  w-9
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
                    text-base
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


            {/* Header */}

            <div
              className="
                mb-3
                shrink-0
                sm:mb-4
                md:mb-5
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
                Create Account 🚀
              </h2>

              <p
                className="
                  mt-1
                  text-sm
                  text-red-100/60
                  sm:text-base
                "
              >
                Let's get you started
              </p>

            </div>


            {/* Error */}

            {error && (
              <div
                role="alert"
                className="
                  mb-3
                  flex
                  shrink-0
                  items-start
                  gap-2.5
                  rounded-xl
                  border
                  border-red-400/40
                  bg-red-500/10
                  p-3
                  sm:mb-4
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


            {/* Success */}

            {successMessage && (
              <div
                role="status"
                className="
                  mb-3
                  flex
                  shrink-0
                  items-start
                  gap-2.5
                  rounded-xl
                  border
                  border-emerald-400/30
                  bg-emerald-500/10
                  p-3
                  sm:mb-4
                "
              >

                <CheckCircle2
                  size={18}
                  className="
                    mt-0.5
                    shrink-0
                    text-emerald-400
                  "
                />

                <div>

                  <p
                    className="
                      text-xs
                      font-semibold
                      text-emerald-300
                      sm:text-sm
                    "
                  >
                    Account created
                  </p>

                  <p
                    className="
                      mt-0.5
                      text-xs
                      leading-5
                      text-emerald-100/80
                    "
                  >
                    {successMessage}.
                    Redirecting you to login...
                  </p>

                </div>

              </div>
            )}


            {/* =================================================
                REGISTER FORM
            ================================================= */}

            <form
              className="
                shrink-0
                space-y-3
                sm:space-y-4
              "
              onSubmit={handleSubmit}
            >

              {/* Full Name */}

              <RegisterInput
                id="register-full-name"
                label="Full Name"
                type="text"
                placeholder="John Doe"
                value={fullName}
                disabled={
                  isSubmitting ||
                  Boolean(successMessage)
                }
                autoComplete="name"
                icon={
                  <UserRound size={17} />
                }
                onChange={(event) => {
                  setFullName(
                    event.target.value,
                  );

                  clearError();
                }}
              />


              {/* Email */}

              <RegisterInput
                id="register-email"
                label="Email"
                type="email"
                placeholder="john@example.com"
                value={email}
                disabled={
                  isSubmitting ||
                  Boolean(successMessage)
                }
                autoComplete="email"
                icon={
                  <Mail size={17} />
                }
                onChange={(event) => {
                  setEmail(
                    event.target.value,
                  );

                  clearError();
                }}
              />


              {/* Password */}

              <RegisterInput
                id="register-password"
                label="Password"
                type={
                  showPassword
                    ? "text"
                    : "password"
                }
                placeholder="Create a password"
                value={password}
                disabled={
                  isSubmitting ||
                  Boolean(successMessage)
                }
                autoComplete="new-password"
                icon={
                  <LockKeyhole size={17} />
                }
                onChange={(event) => {
                  setPassword(
                    event.target.value,
                  );

                  clearError();
                }}
                action={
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
                    disabled={
                      isSubmitting ||
                      Boolean(successMessage)
                    }
                    className="
                      rounded-lg
                      p-1.5
                      text-red-100/50
                      transition
                      hover:bg-red-500/10
                      hover:text-red-100
                    "
                  >
                    {showPassword ? (
                      <EyeOff size={17} />
                    ) : (
                      <Eye size={17} />
                    )}
                  </button>
                }
              />


              {/* Confirm Password */}

              <RegisterInput
                id="register-confirm-password"
                label="Confirm Password"
                type={
                  showConfirmPassword
                    ? "text"
                    : "password"
                }
                placeholder="Confirm password"
                value={confirmPassword}
                disabled={
                  isSubmitting ||
                  Boolean(successMessage)
                }
                autoComplete="new-password"
                icon={
                  <LockKeyhole size={17} />
                }
                onChange={(event) => {
                  setConfirmPassword(
                    event.target.value,
                  );

                  clearError();
                }}
                action={
                  <button
                    type="button"
                    aria-label={
                      showConfirmPassword
                        ? "Hide confirm password"
                        : "Show confirm password"
                    }
                    onClick={() =>
                      setShowConfirmPassword(
                        (value) => !value,
                      )
                    }
                    disabled={
                      isSubmitting ||
                      Boolean(successMessage)
                    }
                    className="
                      rounded-lg
                      p-1.5
                      text-red-100/50
                      transition
                      hover:bg-red-500/10
                      hover:text-red-100
                    "
                  >
                    {showConfirmPassword ? (
                      <EyeOff size={17} />
                    ) : (
                      <Eye size={17} />
                    )}
                  </button>
                }
              />


              {/* Terms */}

              <label
                htmlFor="register-terms"
                className="
                  flex
                  cursor-pointer
                  items-start
                  gap-2
                  text-xs
                  text-red-50/70
                  sm:text-sm
                "
              >

                <input
                  id="register-terms"
                  type="checkbox"
                  checked={acceptedTerms}
                  disabled={
                    isSubmitting ||
                    Boolean(successMessage)
                  }
                  onChange={(event) => {
                    setAcceptedTerms(
                      event.target.checked,
                    );

                    clearError();
                  }}
                  className="
                    mt-0.5
                    h-4
                    w-4
                    shrink-0
                    cursor-pointer
                    rounded
                    border-red-500
                    bg-transparent
                    accent-red-600
                  "
                />

                <span>
                  I agree to the Terms &
                  Conditions
                </span>

              </label>


              {/* Create Account */}

              <button
                type="submit"
                disabled={
                  isSubmitting ||
                  Boolean(successMessage)
                }
                className="
                  flex
                  h-11
                  w-full
                  items-center
                  justify-center
                  rounded-xl
                  bg-gradient-to-r
                  from-red-500
                  via-red-600
                  to-red-700
                  text-sm
                  font-bold
                  text-white
                  shadow-[0_10px_35px_rgba(220,38,38,0.28)]
                  transition
                  duration-200
                  hover:from-red-400
                  hover:via-red-500
                  hover:to-red-600
                  disabled:cursor-not-allowed
                  disabled:opacity-60
                  sm:h-12
                  sm:text-base
                "
              >

                {isSubmitting ? (
                  <span
                    className="
                      flex
                      items-center
                      justify-center
                      gap-2
                    "
                  >

                    <LoaderCircle
                      size={18}
                      className="animate-spin"
                    />

                    Creating Account...

                  </span>
                ) : successMessage ? (
                  <span
                    className="
                      flex
                      items-center
                      justify-center
                      gap-2
                    "
                  >

                    <CheckCircle2
                      size={18}
                    />

                    Account Created

                  </span>
                ) : (
                  "Create Account"
                )}

              </button>

            </form>


            {/* =================================================
                DIVIDER
            ================================================= */}

            <div
              className="
                my-3
                flex
                shrink-0
                items-center
                sm:my-4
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
                  mx-3
                  text-xs
                  font-medium
                  text-red-100/40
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


            {/* Google */}

            <button
              type="button"
              disabled={
                isSubmitting ||
                Boolean(successMessage)
              }
              className="
                flex
                h-11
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
                transition
                hover:bg-gray-50
                disabled:cursor-not-allowed
                disabled:opacity-60
                sm:h-12
                sm:text-base
              "
            >

              <GoogleIcon />

              Continue with Google

            </button>


            {/* Login */}

            <div
              className="
                mt-3
                shrink-0
                text-center
                text-xs
                sm:mt-4
                sm:text-sm
              "
            >

              <span
                className="
                  text-red-100/50
                "
              >
                Already have an account?
              </span>

              <Link
                to="/login"
                className="
                  ml-2
                  font-semibold
                  text-red-400
                  transition
                  hover:text-red-300
                  hover:underline
                "
              >
                Login
              </Link>

            </div>

          </div>

        </section>

      </div>

    </div>
  );
}


/* =========================================================
   REGISTER INPUT
========================================================= */

interface RegisterInputProps {
  id: string;
  label: string;
  type: string;
  placeholder: string;
  value: string;
  disabled: boolean;
  autoComplete: string;
  icon: React.ReactNode;
  action?: React.ReactNode;
  onChange: (
    event: React.ChangeEvent<HTMLInputElement>,
  ) => void;
}


function RegisterInput({
  id,
  label,
  type,
  placeholder,
  value,
  disabled,
  autoComplete,
  icon,
  action,
  onChange,
}: RegisterInputProps) {
  return (
    <div>

      <label
        htmlFor={id}
        className="
          mb-1
          block
          text-xs
          font-medium
          text-white
          sm:mb-1.5
          sm:text-sm
        "
      >
        {label}
      </label>

      <div
        className="
          relative
        "
      >

        <span
          className="
            pointer-events-none
            absolute
            left-3.5
            top-1/2
            -translate-y-1/2
            text-red-400
          "
        >
          {icon}
        </span>

        <input
          id={id}
          type={type}
          placeholder={placeholder}
          value={value}
          disabled={disabled}
          autoComplete={autoComplete}
          onChange={onChange}
          className={`
            h-11
            w-full
            rounded-xl
            border
            border-red-500/50
            bg-black/20
            pl-10
            ${
              action
                ? "pr-12"
                : "pr-4"
            }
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
            sm:h-12
          `}
        />

        {action && (
          <div
            className="
              absolute
              right-2
              top-1/2
              -translate-y-1/2
            "
          >
            {action}
          </div>
        )}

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
        min-h-[135px]
        rounded-xl
        border
        border-red-500/25
        bg-black/15
        p-3
        backdrop-blur-sm
        transition
        hover:border-red-400/40
        hover:bg-red-500/5
        xl:min-h-[155px]
        xl:rounded-2xl
        xl:p-4
      "
    >

      <div
        className="
          mb-2
          flex
          h-9
          w-9
          items-center
          justify-center
          rounded-full
          bg-gradient-to-br
          from-red-400
          to-red-700
          text-white
          xl:h-11
          xl:w-11
        "
      >
        {icon}
      </div>

      <h3
        className="
          text-[10px]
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
          mt-1
          text-[8px]
          leading-3.5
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
   HEXAGON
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
      width="20"
      height="20"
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
   EMAIL VALIDATION
========================================================= */

function isValidEmail(
  email: string,
): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(
    email,
  );
}


/* =========================================================
   REGISTER ERROR PARSER
========================================================= */

function getRegisterErrorMessage(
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


    /* FastAPI custom error */

    if (
      typeof detail ===
      "string"
    ) {
      return detail;
    }


    /* FastAPI validation errors */

    if (Array.isArray(detail)) {
      const validationMessages =
        detail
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
              message,
            ): message is string =>
              Boolean(message),
          );

      if (
        validationMessages.length > 0
      ) {
        return validationMessages.join(
          " ",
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