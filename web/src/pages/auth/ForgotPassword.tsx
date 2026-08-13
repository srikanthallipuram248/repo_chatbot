import { Link } from "react-router-dom";

import {
  LockKeyhole,
  Mail,
  ShieldCheck,
  Sparkles,
} from "lucide-react";


export default function ForgotPassword() {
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
            LEFT SECTION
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

              Secure Account Recovery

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

              Forgot Your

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
                Password?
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
              No worries! Enter your registered
              email address and we'll send you
              a secure password reset link.
            </p>


            {/* Features */}

            <div
              className="
                mt-7
                space-y-3
                xl:mt-9
                xl:space-y-4
              "
            >

              <FeatureItem
                icon={
                  <ShieldCheck size={18} />
                }
              >
                Secure Password Recovery
              </FeatureItem>

              <FeatureItem
                icon={
                  <Mail size={18} />
                }
              >
                Fast Email Verification
              </FeatureItem>

              <FeatureItem
                icon={
                  <LockKeyhole size={18} />
                }
              >
                Enterprise Security
              </FeatureItem>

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
              Your account security matters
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
            RIGHT SECTION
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
              RESET CARD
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

            {/* Mobile Logo */}

            <div
              className="
                mb-5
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


            {/* Header */}

            <div
              className="
                mb-6
                shrink-0
                sm:mb-8
              "
            >

              <div
                className="
                  mb-4
                  flex
                  h-12
                  w-12
                  items-center
                  justify-center
                  rounded-2xl
                  bg-red-500/10
                  text-red-400
                  sm:h-14
                  sm:w-14
                "
              >
                <LockKeyhole
                  size={26}
                />
              </div>

              <h2
                className="
                  text-2xl
                  font-bold
                  tracking-tight
                  sm:text-3xl
                  md:text-4xl
                "
              >
                Reset Password 🔐
              </h2>

              <p
                className="
                  mt-2
                  text-sm
                  leading-6
                  text-red-100/60
                  sm:text-base
                "
              >
                Enter your email to receive
                a secure password reset link.
              </p>

            </div>


            {/* Form */}

            <form
              className="
                shrink-0
                space-y-5
                sm:space-y-6
              "
              onSubmit={(event) => {
                event.preventDefault();
              }}
            >

              {/* Email */}

              <div>

                <label
                  htmlFor="forgot-password-email"
                  className="
                    mb-2
                    block
                    text-xs
                    font-medium
                    text-white
                    sm:text-sm
                  "
                >
                  Email Address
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
                    id="forgot-password-email"
                    type="email"
                    placeholder="john@example.com"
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
                      sm:h-14
                      sm:text-base
                    "
                  />

                </div>

              </div>


              {/* Submit */}

              <button
                type="submit"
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
                  text-sm
                  font-bold
                  text-white
                  shadow-[0_10px_35px_rgba(220,38,38,0.28)]
                  transition
                  hover:from-red-400
                  hover:via-red-500
                  hover:to-red-600
                  hover:shadow-[0_12px_45px_rgba(220,38,38,0.38)]
                  sm:h-14
                  sm:text-base
                "
              >
                Send Reset Link
              </button>

            </form>


            {/* Security information */}

            <div
              className="
                mt-6
                flex
                shrink-0
                items-start
                gap-3
                rounded-xl
                border
                border-red-500/20
                bg-red-500/5
                p-3
                sm:mt-7
                sm:p-4
              "
            >

              <ShieldCheck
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
                  text-red-100/55
                  sm:text-sm
                "
              >
                Your password reset request is
                handled securely. We never display
                or expose your existing password.
              </p>

            </div>


            {/* Back to Login */}

            <div
              className="
                mt-6
                shrink-0
                text-center
                text-xs
                sm:mt-8
                sm:text-sm
              "
            >

              <Link
                to="/login"
                className="
                  font-semibold
                  text-red-400
                  transition
                  hover:text-red-300
                  hover:underline
                "
              >
                ← Back to Login
              </Link>

            </div>

          </div>

        </section>

      </div>

    </div>
  );
}


/* =========================================================
   FEATURE ITEM
========================================================= */

interface FeatureItemProps {
  icon: React.ReactNode;
  children: React.ReactNode;
}


function FeatureItem({
  icon,
  children,
}: FeatureItemProps) {
  return (
    <div
      className="
        flex
        items-center
        gap-3
        text-sm
        text-red-50/80
        xl:text-base
      "
    >

      <div
        className="
          flex
          h-9
          w-9
          shrink-0
          items-center
          justify-center
          rounded-full
          bg-red-500/10
          text-red-400
        "
      >
        {icon}
      </div>

      <span>
        {children}
      </span>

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