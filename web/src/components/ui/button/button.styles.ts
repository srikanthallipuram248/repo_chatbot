import { cva } from "class-variance-authority";

export const buttonStyles = cva(
  "inline-flex items-center justify-center rounded-xl font-medium transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-violet-500 disabled:opacity-50 disabled:pointer-events-none",
  {
    variants: {
      variant: {
        primary:
          "bg-violet-600 text-white hover:bg-violet-700",

        secondary:
          "bg-violet-100 text-violet-700 hover:bg-violet-200",

        outline:
          "border border-gray-300 bg-white hover:bg-gray-50",

        ghost:
          "hover:bg-gray-100",

        danger:
          "bg-red-600 text-white hover:bg-red-700",
      },

      size: {
        sm: "h-9 px-3 text-sm",

        md: "h-11 px-5 text-base",

        lg: "h-12 px-6 text-lg",
      },

      fullWidth: {
        true: "w-full",
        false: "",
      },
    },

    defaultVariants: {
      variant: "primary",
      size: "md",
      fullWidth: false,
    },
  }
);