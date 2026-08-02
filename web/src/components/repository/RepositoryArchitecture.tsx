import AccountTreeOutlinedIcon from "@mui/icons-material/AccountTreeOutlined";
import CheckCircleOutlinedIcon from "@mui/icons-material/CheckCircleOutlined";

import {
  Chip,
  Divider,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  ArchitectureNode,
} from "@/types/repository";

interface RepositoryArchitectureProps {
  architecture: ArchitectureNode[];
}

export default function RepositoryArchitecture({
  architecture,
}: RepositoryArchitectureProps) {
  const frameworks = architecture.filter(
    (item) => item.type === "framework",
  );

  const modules = architecture.filter(
    (item) => item.type === "module",
  );

  const technologies = architecture.filter(
    (item) =>
      item.type === "technology" ||
      item.type === "database" ||
      item.type === "library",
  );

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
        mb={3}
      >
        Architecture Overview
      </Typography>

      {/* Frameworks */}

      <Stack spacing={2}>
        {frameworks.length === 0 ? (
          <Typography
            variant="body2"
            color="text.secondary"
          >
            No frameworks detected.
          </Typography>
        ) : (
          frameworks.map((framework, index) => (
            <Stack
              key={framework.id}
              spacing={1}
              sx={{
                alignItems: "center",
              }}
            >
              <Chip
                icon={<AccountTreeOutlinedIcon />}
                label={framework.name}
                color="primary"
                variant="outlined"
              />

              {index !== frameworks.length - 1 && (
                <Typography
                  color="text.secondary"
                  fontSize={20}
                >
                  ↓
                </Typography>
              )}
            </Stack>
          ))
        )}
      </Stack>

      <Divider sx={{ my: 4 }} />

      {/* Modules */}

      <Typography
        variant="subtitle1"
        fontWeight={600}
        mb={2}
      >
        Repository Modules
      </Typography>

      <Stack
        direction="row"
        spacing={1}
        useFlexGap
        sx={{
          flexWrap: "wrap",
        }}
      >
        {modules.length === 0 ? (
          <Typography
            variant="body2"
            color="text.secondary"
          >
            No modules detected.
          </Typography>
        ) : (
          modules.map((module) => (
            <Chip
              key={module.id}
              icon={<CheckCircleOutlinedIcon />}
              label={module.name}
              color="success"
              variant="outlined"
            />
          ))
        )}
      </Stack>

      <Divider sx={{ my: 4 }} />

      {/* Technologies */}

      <Typography
        variant="subtitle1"
        fontWeight={600}
        mb={2}
      >
        Technology Stack
      </Typography>

      <Stack
        direction="row"
        spacing={1}
        useFlexGap
        sx={{
          flexWrap: "wrap",
        }}
      >
        {technologies.length === 0 ? (
          <Typography
            variant="body2"
            color="text.secondary"
          >
            No technologies detected.
          </Typography>
        ) : (
          technologies.map((tech) => (
            <Chip
              key={tech.id}
              label={tech.name}
            />
          ))
        )}
      </Stack>
    </Paper>
  );
}