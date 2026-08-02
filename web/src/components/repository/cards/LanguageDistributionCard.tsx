import {
  Box,
  LinearProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  LanguageDistribution,
} from "@/types/repository";

interface LanguageDistributionCardProps {
  languages?: LanguageDistribution[];
}

export default function LanguageDistributionCard({
  languages = [],
}: LanguageDistributionCardProps) {
  if (!languages.length) {
    return (
      <Paper
        elevation={0}
        sx={{
          p: 3,
          borderRadius: 3,
          border: "1px solid",
          borderColor: "divider",
          height: "100%",
        }}
      >
        <Typography
          variant="h6"
          fontWeight={600}
          mb={3}
        >
          Top Languages
        </Typography>

        <Typography
          variant="body2"
          color="text.secondary"
        >
          No language information available.
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
        height: "100%",
      }}
    >
      <Typography
        variant="h6"
        fontWeight={600}
        mb={3}
      >
        Top Languages
      </Typography>

      <Stack spacing={2}>
        {languages.map((language, index) => {
          const percentage = Number(
            language.percentage ?? 0,
          );

          return (
            <Box
              key={
                language.language ??
                index
              }
            >
              <Stack
                direction="row"
                justifyContent="space-between"
                alignItems="center"
                mb={0.5}
              >
                <Box>
                  <Typography
                    variant="body2"
                    fontWeight={600}
                  >
                    {language.language ??
                      "Unknown"}
                  </Typography>

                  {(language.files ||
                    language.linesOfCode) && (
                    <Typography
                      variant="caption"
                      color="text.secondary"
                    >
                      {language.files
                        ? `${language.files.toLocaleString()} files`
                        : ""}

                      {language.files &&
                      language.linesOfCode
                        ? " • "
                        : ""}

                      {language.linesOfCode
                        ? `${language.linesOfCode.toLocaleString()} LOC`
                        : ""}
                    </Typography>
                  )}
                </Box>

                <Typography
                  variant="body2"
                  fontWeight={600}
                >
                  {percentage.toFixed(1)}%
                </Typography>
              </Stack>

              <LinearProgress
                variant="determinate"
                value={Math.min(
                  Math.max(
                    percentage,
                    0,
                  ),
                  100,
                )}
                sx={{
                  height: 8,
                  borderRadius: 10,
                }}
              />
            </Box>
          );
        })}
      </Stack>
    </Paper>
  );
}