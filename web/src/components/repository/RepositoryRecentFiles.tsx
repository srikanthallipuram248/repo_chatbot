import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";

import {
  Box,
  Chip,
  Divider,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Paper,
  Typography,
} from "@mui/material";

import type {
  RecentFile,
} from "@/types/repository";

interface RepositoryRecentFilesProps {
  files: RecentFile[];
}

export default function RepositoryRecentFiles({
  files,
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
        mb={2}
      >
        Recent Files
      </Typography>

      {files.length === 0 ? (
        <Typography
          variant="body2"
          color="text.secondary"
        >
          No recent files available.
        </Typography>
      ) : (
        <List disablePadding>
          {files.map((file, index) => (
            <Box key={file.path}>
              <ListItemButton>

                <ListItemIcon>
                  <DescriptionOutlinedIcon color="primary" />
                </ListItemIcon>

                <ListItemText
                  primary={file.path}
                  secondary={
                    file.size
                      ? `${file.lastModified} • ${(
                          file.size / 1024
                        ).toFixed(1)} KB`
                      : file.lastModified
                  }
                />

                <Chip
                  label={file.language}
                  size="small"
                  sx={{ mr: 2 }}
                />

                <ChevronRightIcon />

              </ListItemButton>

              {index !== files.length - 1 && (
                <Divider />
              )}
            </Box>
          ))}
        </List>
      )}
    </Paper>
  );
}