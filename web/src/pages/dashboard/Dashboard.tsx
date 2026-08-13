import {
  FileText,
  MessageSquare,
  BarChart3,
  HardDrive,
  TrendingUp,
  Clock,
  ArrowUpRight,
  Sparkles,
  FolderOpen,
  Activity,
} from "lucide-react";

import StatCard from "../../components/dashboard/StatCard";
import RecentChats from "../../components/dashboard/RecentActivity/RecentChats";
import RecentDocuments from "../../components/dashboard/RecentActivity/RecentDocuments";


export default function Dashboard() {
  return (
    <div
      className="
        w-full
        space-y-6
        pb-6
      "
    >

      {/* =====================================================
          WELCOME HEADER
      ===================================================== */}

      <section
        className="
          relative
          overflow-hidden
          rounded-3xl
          border
          border-red-700/30
          bg-gradient-to-br
          from-red-800
          via-red-600
          to-red-500
          px-5
          py-6
          text-white
          shadow-[0_12px_35px_rgba(220,38,38,0.20)]
          sm:px-7
          sm:py-7
          lg:px-8
          lg:py-8
        "
      >

        {/* Decorative background */}

        <div
          className="
            pointer-events-none
            absolute
            -right-20
            -top-24
            h-64
            w-64
            rounded-full
            bg-white/10
            blur-3xl
          "
        />

        <div
          className="
            pointer-events-none
            absolute
            -bottom-24
            right-1/4
            h-52
            w-52
            rounded-full
            bg-red-300/10
            blur-3xl
          "
        />

        <div
          className="
            pointer-events-none
            absolute
            -left-20
            -bottom-28
            h-52
            w-52
            rounded-full
            bg-red-200/10
            blur-3xl
          "
        />


        <div className="relative z-10">

          {/* Workspace badge */}

          <div
            className="
              mb-4
              inline-flex
              items-center
              gap-2
              rounded-full
              border
              border-white/20
              bg-white/10
              px-3
              py-1.5
              text-xs
              font-medium
              backdrop-blur-md
            "
          >
            <Sparkles size={14} />

            <span>
              AI Workspace
            </span>
          </div>


          <div
            className="
              flex
              flex-col
              justify-between
              gap-5
              md:flex-row
              md:items-end
            "
          >

            <div>

              <h1
                className="
                  text-2xl
                  font-bold
                  tracking-tight
                  sm:text-3xl
                  lg:text-4xl
                "
              >
                Welcome back, Srikanth 👋
              </h1>


              <p
                className="
                  mt-2
                  max-w-2xl
                  text-sm
                  leading-6
                  text-red-50
                  sm:text-base
                "
              >
                Here's what's happening in your
                AI Workspace today.
              </p>

            </div>


            {/* Workspace status */}

            <div
              className="
                hidden
                items-center
                gap-2
                rounded-xl
                border
                border-white/20
                bg-white/10
                px-4
                py-2.5
                text-sm
                font-medium
                backdrop-blur-md
                sm:flex
              "
            >
              <Activity size={16} />

              <span>
                Workspace active
              </span>
            </div>

          </div>

        </div>

      </section>


      {/* =====================================================
          WORKSPACE OVERVIEW
      ===================================================== */}

      <section>

        <div
          className="
            mb-4
            flex
            items-end
            justify-between
            gap-4
          "
        >

          <div>

            <h2
              className="
                text-lg
                font-bold
                text-slate-900
              "
            >
              Workspace Overview
            </h2>


            <p
              className="
                mt-1
                text-sm
                text-slate-500
              "
            >
              Your workspace activity at a glance.
            </p>

          </div>

        </div>


        {/* KPI cards */}

        <div
          className="
            grid
            grid-cols-1
            gap-4
            sm:grid-cols-2
            xl:grid-cols-4
          "
        >

          <StatCard
            title="Documents"
            value="145"
            subtitle="+12 this week"
            icon={
              <FileText size={24} />
            }
          />


          <StatCard
            title="AI Chats"
            value="328"
            subtitle="+24 today"
            icon={
              <MessageSquare size={24} />
            }
          />


          <StatCard
            title="Reports"
            value="56"
            subtitle="Generated"
            icon={
              <BarChart3 size={24} />
            }
          />


          <StatCard
            title="Storage"
            value="72%"
            subtitle="18 GB / 25 GB"
            icon={
              <HardDrive size={24} />
            }
          />

        </div>

      </section>


      {/* =====================================================
          ANALYTICS
      ===================================================== */}

      <section
        className="
          grid
          grid-cols-1
          gap-5
          xl:grid-cols-3
        "
      >

        {/* ===================================================
            AI USAGE
        =================================================== */}

        <div
          className="
            min-w-0
            rounded-3xl
            border
            border-slate-200
            bg-white
            p-5
            shadow-sm
            transition-shadow
            duration-200
            hover:shadow-md
            sm:p-6
            xl:col-span-2
          "
        >

          <div
            className="
              flex
              items-start
              justify-between
              gap-4
            "
          >

            <div>

              <div
                className="
                  flex
                  items-center
                  gap-2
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
                    rounded-xl
                    bg-red-50
                    text-red-600
                  "
                >
                  <TrendingUp size={18} />
                </div>


                <h2
                  className="
                    text-lg
                    font-bold
                    text-slate-900
                  "
                >
                  AI Usage
                </h2>

              </div>


              <p
                className="
                  mt-2
                  text-sm
                  text-slate-500
                "
              >
                Monitor your AI activity and usage.
              </p>

            </div>


            <button
              type="button"
              className="
                hidden
                items-center
                gap-1
                rounded-lg
                px-3
                py-2
                text-xs
                font-semibold
                text-violet-600
                transition
                hover:bg-violet-50
                sm:flex
              "
            >
              View details

              <ArrowUpRight size={14} />
            </button>

          </div>


          {/* Chart placeholder */}

          <div
            className="
              relative
              mt-6
              flex
              h-56
              items-center
              justify-center
              overflow-hidden
              rounded-2xl
              border
              border-dashed
              border-slate-200
              bg-gradient-to-br
              from-slate-50
              via-white
              to-violet-50/50
              sm:h-64
            "
          >

            {/* Chart grid */}

            <div
              className="
                absolute
                inset-x-8
                bottom-8
                h-px
                bg-slate-200
              "
            />

            <div
              className="
                absolute
                inset-x-8
                bottom-20
                border-t
                border-dashed
                border-slate-200
              "
            />

            <div
              className="
                absolute
                inset-x-8
                bottom-32
                border-t
                border-dashed
                border-slate-200
              "
            />


            {/* Placeholder */}

            <div
              className="
                relative
                z-10
                text-center
              "
            >

              <div
                className="
                  mx-auto
                  flex
                  h-12
                  w-12
                  items-center
                  justify-center
                  rounded-2xl
                  bg-gradient-to-br
                  from-violet-100
                  to-indigo-100
                  text-violet-600
                "
              >
                <BarChart3 size={23} />
              </div>


              <p
                className="
                  mt-3
                  text-sm
                  font-semibold
                  text-slate-600
                "
              >
                AI usage analytics
              </p>


              <p
                className="
                  mt-1
                  text-xs
                  text-slate-400
                "
              >
                Chart will be connected later
              </p>

            </div>

          </div>

        </div>


        {/* ===================================================
            STORAGE
        =================================================== */}

        <div
          className="
            min-w-0
            rounded-3xl
            border
            border-slate-200
            bg-white
            p-5
            shadow-sm
            transition-shadow
            duration-200
            hover:shadow-md
            sm:p-6
          "
        >

          <div>

            <div
              className="
                flex
                items-center
                gap-2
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
                  rounded-xl
                  bg-violet-50
                  text-violet-600
                "
              >
                <HardDrive size={18} />
              </div>


              <h2
                className="
                  text-lg
                  font-bold
                  text-slate-900
                "
              >
                Storage
              </h2>

            </div>


            <p
              className="
                mt-2
                text-sm
                text-slate-500
              "
            >
              Workspace storage usage.
            </p>

          </div>


          <div className="mt-8">

            <div
              className="
                flex
                items-end
                justify-between
                gap-3
              "
            >

              <span
                className="
                  text-4xl
                  font-bold
                  tracking-tight
                  text-slate-900
                "
              >
                72%
              </span>


              <span
                className="
                  text-sm
                  font-medium
                  text-slate-500
                "
              >
                18 / 25 GB
              </span>

            </div>


            {/* Progress */}

            <div
              className="
                mt-5
                h-3
                overflow-hidden
                rounded-full
                bg-slate-100
              "
            >

              <div
                className="
                  h-full
                  w-[72%]
                  rounded-full
                  bg-gradient-to-r
                  from-red-700
                  via-red-600
                  to-red-500
                "
              />

            </div>


            <div
              className="
                mt-4
                flex
                items-center
                justify-between
                text-xs
              "
            >

              <span className="text-slate-400">
                7 GB remaining
              </span>


              <span
                className="
                  font-semibold
                  text-violet-600
                "
              >
                72% used
              </span>

            </div>

          </div>


          {/* Storage summary */}

          <div
            className="
              mt-8
              grid
              grid-cols-2
              gap-3
            "
          >

            <div
              className="
                rounded-2xl
                border
                border-violet-100
                bg-violet-50/60
                p-4
              "
            >

              <FolderOpen
                size={18}
                className="text-violet-600"
              />


              <p
                className="
                  mt-3
                  text-lg
                  font-bold
                  text-slate-900
                "
              >
                145
              </p>


              <p
                className="
                  text-xs
                  text-slate-500
                "
              >
                Documents
              </p>

            </div>


            <div
              className="
                rounded-2xl
                border
                border-indigo-100
                bg-indigo-50/60
                p-4
              "
            >

              <HardDrive
                size={18}
                className="text-indigo-600"
              />


              <p
                className="
                  mt-3
                  text-lg
                  font-bold
                  text-slate-900
                "
              >
                18 GB
              </p>


              <p
                className="
                  text-xs
                  text-slate-500
                "
              >
                Used storage
              </p>

            </div>

          </div>

        </div>

      </section>


      {/* =====================================================
          RECENT ACTIVITY
      ===================================================== */}

      <section>

        <div
          className="
            mb-4
          "
        >

          <h2
            className="
              text-lg
              font-bold
              text-slate-900
            "
          >
            Recent Activity
          </h2>


          <p
            className="
              mt-1
              text-sm
              text-slate-500
            "
          >
            Your latest conversations and documents.
          </p>

        </div>


        <div
          className="
            grid
            min-w-0
            grid-cols-1
            gap-5
            xl:grid-cols-2
          "
        >

          {/* =================================================
              RECENT CHATS
          ================================================= */}

          <div
            className="
              min-w-0
              overflow-hidden
              rounded-3xl
              border
              border-slate-200
              bg-white
              p-5
              shadow-sm
              transition-shadow
              duration-200
              hover:shadow-md
              sm:p-6
            "
          >

            <div
              className="
                mb-5
                flex
                items-center
                gap-3
              "
            >

              <div
                className="
                  flex
                  h-10
                  w-10
                  shrink-0
                  items-center
                  justify-center
                  rounded-xl
                  bg-violet-50
                  text-violet-600
                "
              >
                <Clock size={19} />
              </div>


              <div>

                <h3
                  className="
                    text-base
                    font-bold
                    text-slate-900
                  "
                >
                  Recent Chats
                </h3>


                <p
                  className="
                    text-xs
                    text-slate-500
                  "
                >
                  Latest AI conversations
                </p>

              </div>

            </div>


            <div className="min-w-0">
              <RecentChats />
            </div>

          </div>


          {/* =================================================
              RECENT DOCUMENTS
          ================================================= */}

          <div
            className="
              min-w-0
              overflow-hidden
              rounded-3xl
              border
              border-slate-200
              bg-white
              p-5
              shadow-sm
              transition-shadow
              duration-200
              hover:shadow-md
              sm:p-6
            "
          >

            <div
              className="
                mb-5
                flex
                items-center
                gap-3
              "
            >

              <div
                className="
                  flex
                  h-10
                  w-10
                  shrink-0
                  items-center
                  justify-center
                  rounded-xl
                  bg-violet-50
                  text-violet-600
                "
              >
                <FileText size={19} />
              </div>


              <div>

                <h3
                  className="
                    text-base
                    font-bold
                    text-slate-900
                  "
                >
                  Recent Documents
                </h3>


                <p
                  className="
                    text-xs
                    text-slate-500
                  "
                >
                  Latest uploaded documents
                </p>

              </div>

            </div>


            <div className="min-w-0">
              <RecentDocuments />
            </div>

          </div>

        </div>

      </section>

    </div>
  );
}