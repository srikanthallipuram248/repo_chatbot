import { memo } from "react";

import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";

import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import List from "@mui/material/List";
import ListItemButton from "@mui/material/ListItemButton";
import ListItemIcon from "@mui/material/ListItemIcon";
import ListItemText from "@mui/material/ListItemText";
import Paper from "@mui/material/Paper";
import Tooltip from "@mui/material/Tooltip";
import Typography from "@mui/material/Typography";

import type {
  RecentFile,
} from "@/types/repository";

interface RepositoryRecentFilesProps {
  files?: RecentFile[];
}

function formatFileSize(
  size?: number,
): string {
  if (!size || size <= 0) {
    return "";
  }

  if (size >= 1024 * 1024) {
    return `${(
      size /
      (1024 * 1024)
    ).toFixed(2)} MB`;
  }

  return `${(
    size / 1024
  ).toFixed(1)} KB`;
}

function RepositoryRecentFiles({
  files = [],
}: RepositoryRecentFilesProps) {
  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
      }}
    >
      <Typography
        variant="h6"
        fontWeight={600}
        sx={{ mb: 2 }}
      >
        Recent Files
      </Typography>

      {files.length === 0 ? (
        <Box
          sx={{
            py: 4,
            textAlign: "center",
          }}
        >
          <DescriptionOutlinedIcon
            color="disabled"
            sx={{
              fontSize: 42,
              mb: 1,
            }}
          />

          <Typography
            variant="body2"
            color="text.secondary"
          >
            No recent files available.
          </Typography>
        </Box>
      ) : (
        <List disablePadding>
          {files.map(
            (
              file,
              index,
            ) => {
              const secondary =
                file.size != null
                  ? `${file.lastModified} • ${formatFileSize(
                      file.size,
                    )}`
                  : file.lastModified;

              return (
                <Box
                  key={`${file.path}-${index}`}
                >
                  <ListItemButton>
                    <ListItemIcon>
                      <DescriptionOutlinedIcon color="primary" />
                    </ListItemIcon>

                    <Tooltip
                      title={file.path}
                      arrow
                    >
                      <ListItemText
                        primary={file.path}
                        secondary={secondary}
                        primaryTypographyProps={{
                          noWrap: true,
                        }}
                      />
                    </Tooltip>

                    <Chip
                      size="small"
                      variant="outlined"
                      color="primary"
                      label={
                        file.language ||
                        "Unknown"
                      }
                      sx={{ mr: 2 }}
                    />

                    <ChevronRightIcon color="action" />
                  </ListItemButton>

                  {index <
                    files.length - 1 && (
                    <Divider />
                  )}
                </Box>
              );
            },
          )}
        </List>
      )}
    </Paper>
  );
}

export default memo(
  RepositoryRecentFiles,
);