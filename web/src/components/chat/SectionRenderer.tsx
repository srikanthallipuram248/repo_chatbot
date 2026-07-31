import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import remarkGfm from "remark-gfm";

import "highlight.js/styles/github.css";

import type { ChatMessage } from "@/types/chat.types";

interface SectionRendererProps {
  message: ChatMessage;
}

export default function SectionRenderer({
  message,
}: SectionRendererProps) {
  if (!message.content?.trim()) {
    return null;
  }

  return (
    <div
      className="
        prose
        prose-slate
        max-w-none

        /* Headings */

        prose-headings:font-semibold
        prose-headings:text-slate-900
        prose-headings:tracking-tight

        prose-h1:text-2xl
        prose-h1:mb-5
        prose-h1:mt-0

        prose-h2:text-xl
        prose-h2:mt-10
        prose-h2:mb-4
        prose-h2:border-b
        prose-h2:border-slate-200
        prose-h2:pb-2

        prose-h3:text-lg
        prose-h3:mt-8
        prose-h3:mb-3

        prose-h4:text-base
        prose-h4:mt-6
        prose-h4:mb-2

        /* Paragraphs */

        prose-p:text-[15px]
        prose-p:leading-7
        prose-p:text-slate-700
        prose-p:my-4

        /* Lists */

        prose-ul:pl-6
        prose-ul:space-y-2

        prose-ol:pl-6
        prose-ol:space-y-2

        prose-li:text-slate-700
        prose-li:leading-7
        prose-li:marker:text-slate-400

        /* Strong */

        prose-strong:font-semibold
        prose-strong:text-slate-900

        /* Inline Code */

        prose-code:rounded-md
        prose-code:bg-slate-100
        prose-code:px-1.5
        prose-code:py-1
        prose-code:text-[13px]
        prose-code:font-medium
        prose-code:text-pink-600
        prose-code:before:content-none
        prose-code:after:content-none

        /* Code Blocks */

        prose-pre:overflow-x-auto
        prose-pre:rounded-xl
        prose-pre:border
        prose-pre:border-slate-700
        prose-pre:bg-[#0f172a]
        prose-pre:p-5
        prose-pre:shadow-lg

        /* Tables */

        prose-table:my-6
        prose-table:w-full
        prose-table:border
        prose-table:border-slate-200
        prose-table:rounded-xl

        prose-thead:border-b
        prose-thead:border-slate-200

        prose-th:bg-slate-100
        prose-th:px-4
        prose-th:py-3
        prose-th:text-left
        prose-th:font-semibold
        prose-th:text-slate-900

        prose-td:px-4
        prose-td:py-3
        prose-td:text-slate-700

        prose-tr:border-b
        prose-tr:border-slate-100

        /* Blockquotes */

        prose-blockquote:not-italic
        prose-blockquote:border-l-4
        prose-blockquote:border-blue-500
        prose-blockquote:bg-blue-50
        prose-blockquote:rounded-r-xl
        prose-blockquote:px-5
        prose-blockquote:py-3
        prose-blockquote:text-slate-700

        /* Horizontal Rule */

        prose-hr:my-8
        prose-hr:border-slate-200

        /* Images */

        prose-img:rounded-xl
        prose-img:shadow-md
        prose-img:border
        prose-img:border-slate-200

        /* Links */

        prose-a:font-medium
        prose-a:text-blue-600
        prose-a:no-underline
        hover:prose-a:underline
        hover:prose-a:text-blue-700
      "
    >
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeHighlight]}
      >
        {message.content}
      </ReactMarkdown>
    </div>
  );
}