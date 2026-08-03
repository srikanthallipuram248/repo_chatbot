import AccountTreeOutlinedIcon from "@mui/icons-material/AccountTreeOutlined";
import FolderOutlinedIcon from "@mui/icons-material/FolderOutlined";

import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type {
  ArchitectureNode,
} from "@/types/repository";

interface RepositoryArchitectureProps {
  architecture?: ArchitectureNode[];
}

export default function RepositoryArchitecture({
  architecture = [],
}: RepositoryArchitectureProps) {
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
        sx={{ mb: 3 }}
      >
        Repository Structure
      </Typography>

      {architecture.length === 0 ? (
        <Typography
          variant="body2"
          color="text.secondary"
        >
          No repository structure available.
        </Typography>
      ) : (
        <>
          <Typography
            variant="subtitle2"
            color="text.secondary"
            sx={{ mb: 2 }}
          >
            Top Level Directories
          </Typography>

          <Stack
            direction="row"
            spacing={1}
            useFlexGap
            sx={{
              flexWrap: "wrap",
            }}
          >
            {architecture.map((directory) => (
              <Chip
                key={directory.id}
                icon={<FolderOutlinedIcon />}
                label={directory.name}
                color="primary"
                variant="outlined"
              />
            ))}
          </Stack>

          <Divider sx={{ my: 3 }} />

          <Stack
            direction="row"
            spacing={2}
            sx={{
              flexWrap: "wrap",
            }}
          >
            <Chip
              icon={<AccountTreeOutlinedIcon />}
              label={`${architecture.length} Top Level Directories`}
              color="success"
            />
          </Stack>
        </>
      )}
    </Paper>
  );
}