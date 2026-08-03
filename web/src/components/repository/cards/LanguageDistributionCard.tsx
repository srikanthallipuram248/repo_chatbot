import { memo, useMemo } from "react";

import Box from "@mui/material/Box";
import LinearProgress from "@mui/material/LinearProgress";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type {
  LanguageDistribution,
} from "@/types/repository";

interface LanguageDistributionCardProps {
  languages?: LanguageDistribution[];
}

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
          borderRadius: 3,
          border: "1px solid",
          borderColor: "divider",
          height: "100%",
        }}
      >
        <Typography
          variant="h6"
          fontWeight={600}
          sx={{ mb: 3 }}
        >
          Top Languages
        </Typography>

        {sortedLanguages.length === 0 ? (
          <Typography
            variant="body2"
            color="text.secondary"
          >
            No language information available.
          </Typography>
        ) : (
          <Stack spacing={2}>
            {sortedLanguages.map(
              (language, index) => {
                const percentage = Math.max(
                  0,
                  Math.min(
                    Number(
                      language.percentage ?? 0,
                    ),
                    100,
                  ),
                );

                return (
                  <Box
                    key={
                      language.language ||
                      String(index)
                    }
                  >
                    <Stack
                      direction="row"
                      sx={{
                        justifyContent:
                          "space-between",
                        alignItems: "center",
                        mb: 0.75,
                      }}
                    >
                      <Box>
                        <Typography
                          variant="body2"
                          fontWeight={600}
                        >
                          {language.language ||
                            "Unknown"}
                        </Typography>

                        {language.files !==
                          undefined && (
                          <Typography
                            variant="caption"
                            color="text.secondary"
                          >
                            {language.files.toLocaleString()}{" "}
                            files
                          </Typography>
                        )}
                      </Box>

                      <Typography
                        variant="body2"
                        fontWeight={700}
                      >
                        {percentage.toFixed(1)}%
                      </Typography>
                    </Stack>

                    <LinearProgress
                      variant="determinate"
                      value={percentage}
                      sx={{
                        height: 8,
                        borderRadius: 10,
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