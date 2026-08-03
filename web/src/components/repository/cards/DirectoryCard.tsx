import { memo, useMemo } from "react";

import FolderOutlinedIcon from "@mui/icons-material/FolderOutlined";

import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type {
  DirectorySummary,
} from "@/types/repository";

interface DirectoryCardProps {
  directories?: DirectorySummary[];
}

const DirectoryCard = memo(
  function DirectoryCard({
    directories = [],
  }: DirectoryCardProps) {
    const sortedDirectories = useMemo(
      () =>
        [...directories]
          .sort(
            (a, b) =>
              (b.fileCount ?? 0) -
              (a.fileCount ?? 0),
          )
          .slice(0, 10),
      [directories],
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
          Top Directories
        </Typography>

        {sortedDirectories.length === 0 ? (
          <Typography
            variant="body2"
            color="text.secondary"
          >
            No directory information available.
          </Typography>
        ) : (
          <Stack spacing={2}>
            {sortedDirectories.map(
              (directory, index) => (
                <Box
                  key={
                    directory.path ||
                    `directory-${index}`
                  }
                  sx={{
                    display: "flex",
                    justifyContent:
                      "space-between",
                    alignItems: "center",
                    gap: 2,
                  }}
                >
                  <Stack
                    direction="row"
                    spacing={1}
                    sx={{
                      alignItems: "center",
                      flex: 1,
                      minWidth: 0,
                    }}
                  >
                    <FolderOutlinedIcon
                      color="primary"
                      fontSize="small"
                    />

                    <Box
                      sx={{
                        flex: 1,
                        minWidth: 0,
                      }}
                    >
                      <Typography
                        variant="body2"
                        fontWeight={600}
                        noWrap
                      >
                        {directory.path}
                      </Typography>

                      {directory.linesOfCode !==
                        undefined && (
                        <Typography
                          variant="caption"
                          color="text.secondary"
                        >
                          {directory.linesOfCode.toLocaleString()}{" "}
                          LOC
                        </Typography>
                      )}
                    </Box>
                  </Stack>

                  <Chip
                    size="small"
                    color="primary"
                    variant="outlined"
                    label={`${directory.fileCount.toLocaleString()} files`}
                  />
                </Box>
              ),
            )}
          </Stack>
        )}
      </Paper>
    );
  },
);

export default DirectoryCard;