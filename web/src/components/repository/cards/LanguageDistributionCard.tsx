import { memo, useMemo } from "react";

import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import LinearProgress from "@mui/material/LinearProgress";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import CodeRoundedIcon from "@mui/icons-material/CodeRounded";

import type {
  LanguageDistribution,
} from "@/types/repository";

interface LanguageDistributionCardProps {
  languages?: LanguageDistribution[];
}

const languageColors: Record<string, string> = {
  TypeScript: "#3178C6",
  JavaScript: "#F7DF1E",
  Python: "#3776AB",
  Java: "#F89820",
  Go: "#00ADD8",
  Rust: "#DEA584",
  PHP: "#777BB4",
  C: "#A8B9CC",
  "C++": "#00599C",
  "C#": "#512BD4",
  HTML: "#E34F26",
  CSS: "#1572B6",
  SCSS: "#CC6699",
  Vue: "#42B883",
  React: "#61DAFB",
  Kotlin: "#7F52FF",
  Swift: "#FA7343",
  Ruby: "#CC342D",
};

const getLanguageColor = (
  language: string,
) =>
  languageColors[language] ??
  "#1976D2";

const LanguageDistributionCard = memo(
  function LanguageDistributionCard({
    languages = [],
  }: LanguageDistributionCardProps) {
    const sortedLanguages = useMemo(
  () =>
    [...languages]
      .sort(
        (a, b) =>
          (b.percentage ?? 0) -
          (a.percentage ?? 0),
      )
      .slice(0, 10),
  [languages],
);

return (
  <Paper
    elevation={0}
    sx={{
      p: 3,
      borderRadius: 4,
      border: "1px solid #E5E7EB",
      bgcolor: "#fff",
      boxShadow:
        "0 2px 10px rgba(15,23,42,.05)",
      height: "100%",
    }}
  >
    <Stack
      direction="row"
      justifyContent="space-between"
      alignItems="center"
      mb={3}
    >
      <Stack
        direction="row"
        spacing={1}
        alignItems="center"
      >
        <CodeRoundedIcon color="primary" />

        <Typography
          variant="h6"
          fontWeight={700}
        >
          Programming Languages
        </Typography>
      </Stack>

      <Chip
        size="small"
        label={`${sortedLanguages.length} Languages`}
        variant="outlined"
      />
    </Stack>

    {sortedLanguages.length === 0 ? (
      <Typography
        color="text.secondary"
      >
        No language information available.
      </Typography>
    ) : (
      <Stack spacing={2}>
        {sortedLanguages.map(
          (language, index) => {
            const percentage =
              Math.max(
                0,
                Math.min(
                  Number(
                    language.percentage ??
                      0,
                  ),
                  100,
                ),
              );

            const color =
              getLanguageColor(
                language.language,
              );

            return (
              <Box
                key={
                  language.language ??
                  String(index)
                }
                sx={{
                  p: 1.5,
                  borderRadius: 2,
                  transition:
                    "all .2s ease",

                  "&:hover": {
                    bgcolor:
                      "#F8FAFC",
                  },
                }}
              >
                <Stack
                  direction="row"
                  justifyContent="space-between"
                  alignItems="center"
                  mb={1}
                >
                  <Stack
                    direction="row"
                    spacing={1.5}
                    alignItems="center"
                  >
                    <Box
                      sx={{
                        width: 10,
                        height: 10,
                        borderRadius:
                          "50%",
                        bgcolor: color,
                      }}
                    />

                    <Box>
                      <Typography
                        fontWeight={600}
                      >
                        {language.language}
                      </Typography>

                      <Typography
                        variant="caption"
                        color="text.secondary"
                      >
                        {language.files?.toLocaleString() ??
                          0}{" "}
                        source files
                      </Typography>
                    </Box>
                  </Stack>

                  <Chip
                    size="small"
                    label={`${percentage.toFixed(
                      1,
                    )}%`}
                    sx={{
                      fontWeight: 700,
                    }}
                  />
                </Stack>

                <LinearProgress
                  variant="determinate"
                  value={percentage}
                  sx={{
                    height: 10,
                    borderRadius: 999,
                    bgcolor:
                      "#EEF2F6",

                    "& .MuiLinearProgress-bar":
                      {
                        backgroundColor:
                          color,
                        borderRadius:
                          999,
                      },
                  }}
                />
              </Box>
            );
          },
        )}
      </Stack>
    )}
  </Paper>
);
},
);

export default LanguageDistributionCard;