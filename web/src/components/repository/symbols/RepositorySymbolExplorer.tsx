import { useEffect, useState } from "react";

import ClassRoundedIcon from "@mui/icons-material/ClassRounded";
import FunctionsRoundedIcon from "@mui/icons-material/FunctionsRounded";
import DataObjectRoundedIcon from "@mui/icons-material/DataObjectRounded";
import ChevronRightRoundedIcon from "@mui/icons-material/ChevronRightRounded";

import {
  Alert,
  Avatar,
  Box,
  Chip,
  CircularProgress,
  Divider,
  List,
  ListItemButton,
  ListItemText,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import repositoryApi from "@/api/repositoryApi";

import type {
  RepositorySymbolsResponse,
  RepositorySymbolResponse,
} from "@/api/repositoryApi";

interface RepositorySymbolExplorerProps {
  repositoryId: string;
}

export default function RepositorySymbolExplorer({
  repositoryId,
}: RepositorySymbolExplorerProps) {
  const [data, setData] =
    useState<RepositorySymbolsResponse | null>(
      null,
    );

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  useEffect(() => {
    void loadSymbols();
  }, [repositoryId]);

  const loadSymbols =
    async () => {
      try {
        setLoading(true);

        setError("");

        const response =
          await repositoryApi.getRepositorySymbols(
            repositoryId,
          );

        setData(response);
      } catch {
        setError(
          "Unable to load repository symbols.",
        );
      } finally {
        setLoading(false);
      }
    };

  const getIcon = (
    type: string,
  ) => {
    switch (type) {
      case "class":
        return <ClassRoundedIcon />;

      case "interface":
        return <DataObjectRoundedIcon />;

      default:
        return <FunctionsRoundedIcon />;
    }
  };

  const getColor = (
    type: string,
  ) => {
    switch (type) {
      case "class":
        return "#2563EB";

      case "interface":
        return "#7C3AED";

      case "enum":
        return "#EA580C";

      case "function":
        return "#059669";

      case "method":
        return "#0284C7";

      default:
        return "#64748B";
    }
  };

  if (loading) {
    return (
      <Paper
        elevation={0}
        sx={{
          minHeight: 600,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          borderRadius: 4,
        }}
      >
        <CircularProgress />
      </Paper>
    );
  }

  if (error || !data) {
    return (
      <Alert severity="error">
        {error ||
          "Unable to load symbols."}
      </Alert>
    );
  }

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
      }}
    >
      <Stack spacing={3}>
      <Stack
  direction="row"
  justifyContent="space-between"
  alignItems="center"
>
  <Typography
    variant="h5"
    fontWeight={700}
  >
    Repository Symbols
  </Typography>

  <Chip
    color="primary"
    label={`${data.total_symbols} Symbols`}
  />
</Stack>

<Divider />

<Stack
  direction="row"
  spacing={2}
  flexWrap="wrap"
  useFlexGap
>
  <Chip
    color="primary"
    label="Indexed Repository"
  />

  <Chip
    color="success"
    label={`Total Symbols: ${data.total_symbols}`}
  />
</Stack>

{data.symbols.length === 0 ? (
  <Box
    sx={{
      py: 8,
      textAlign: "center",
    }}
  >
    <FunctionsRoundedIcon
      sx={{
        fontSize: 64,
        color: "#CBD5E1",
        mb: 2,
      }}
    />

    <Typography
      variant="h6"
      fontWeight={600}
    >
      No symbols found
    </Typography>

    <Typography
      color="text.secondary"
    >
      Symbol analysis has not detected any
      classes, functions, methods, or
      interfaces in this repository.
    </Typography>
  </Box>
) : (
  <List disablePadding>

  {data.symbols
    .slice(0, 200)
    .map(
  (
    symbol: RepositorySymbolResponse,
    index,
  ) => (
    <Box
      key={`${symbol.file}-${symbol.line}-${index}`}
    >
      <ListItemButton
        sx={{
          borderRadius: 2,
          py: 1.5,
        }}
      >
        <Avatar
          sx={{
            bgcolor: `${getColor(symbol.type)}20`,
            color: getColor(symbol.type),
            mr: 2,
          }}
        >
          {getIcon(symbol.type)}
        </Avatar>

        <ListItemText
          primary={
            <Typography
              fontWeight={600}
            >
              {symbol.name}
            </Typography>
          }
          secondary={
            <Stack
              direction="row"
              spacing={1}
              flexWrap="wrap"
              useFlexGap
            >
              <Typography
                variant="caption"
                color="text.secondary"
              >
                {symbol.file}
              </Typography>

              <Typography
                variant="caption"
                color="text.secondary"
              >
                Line {symbol.line}
              </Typography>
            </Stack>
          }
        />

        <Chip
            size="small"
            label={symbol.type}
            sx={{
                bgcolor: `${getColor(symbol.type)}20`,
                color: getColor(symbol.type),
                fontWeight: 600,
            }}
        />

        <ChevronRightRoundedIcon
          sx={{
            ml: 2,
            color: "text.secondary",
          }}
        />
      </ListItemButton>

      {index <
        data.symbols.length - 1 && (
        <Divider />
      )}
    </Box>
  ),
)}
  </List>
)}

<Divider />

<Stack
  direction="row"
  justifyContent="space-between"
  alignItems="center"
  flexWrap="wrap"
  useFlexGap
>
  <Typography
    variant="body2"
    color="text.secondary"
  >
    Repository symbol analysis is generated from the
    indexed source code and includes classes,
    functions, methods, interfaces, enums, and
    constants discovered during parsing.
  </Typography>

  <Chip
    color="success"
    variant="outlined"
    label={`${data.total_symbols} Symbols Indexed`}
  />
</Stack>

</Stack>
</Paper>
);
}