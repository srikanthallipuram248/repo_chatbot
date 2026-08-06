import { useEffect, useMemo, useState } from "react";

import Grid from "@mui/material/Grid";
import Stack from "@mui/material/Stack";
import Alert from "@mui/material/Alert";
import CircularProgress from "@mui/material/CircularProgress";
import Paper from "@mui/material/Paper";
import Box from "@mui/material/Box";

import repositoryApi from "@/api/repositoryApi";

import type {
  RepositoryTreeNode,
  RepositoryFileResponse,
} from "@/api/repositoryApi";

import type {
  RepositoryBreadcrumbItem,
} from "@/types/repository";

import RepositoryBreadcrumb from "./RepositoryBreadcrumb";
import RepositoryFileViewer from "./RepositoryFileViewer";
import RepositorySearch from "./RepositorySearch";
import RepositoryTree from "./RepositoryTree";

interface RepositoryExplorerProps {
  repositoryId: string;
}

export default function RepositoryExplorer({
  repositoryId,
}: RepositoryExplorerProps) {
  const [tree, setTree] = useState<
    RepositoryTreeNode[]
  >([]);

  const [selectedFile, setSelectedFile] =
    useState<RepositoryFileResponse | null>(
      null,
    );

  const [selectedPath, setSelectedPath] =
    useState("");

  const [search, setSearch] =
    useState("");

  const [loadingTree, setLoadingTree] =
    useState(true);

  const [loadingFile, setLoadingFile] =
    useState(false);

  const [error, setError] =
    useState("");

  // -----------------------------------------------------
  // Load Repository Tree
  // -----------------------------------------------------

  useEffect(() => {
    void loadTree();
  }, [repositoryId]);

  const loadTree = async () => {
    try {
      setLoadingTree(true);

      setError("");

      setSelectedFile(null);

      setSelectedPath("");

      const response =
        await repositoryApi.getRepositoryTree(
          repositoryId,
        );

      setTree(response.tree);
    } catch {
      setError(
        "Unable to load repository tree.",
      );
    } finally {
      setLoadingTree(false);
    }
  };

  // -----------------------------------------------------
  // Load File
  // -----------------------------------------------------

  const loadFile = async (
    node: RepositoryTreeNode,
  ) => {
    if (node.type !== "file") {
      return;
    }

    try {
      setLoadingFile(true);

      setError("");

      const response =
        await repositoryApi.getRepositoryFile(
          repositoryId,
          node.path,
        );

      setSelectedFile(response);

      setSelectedPath(node.path);
    } catch {
      setError("Unable to load file.");
    } finally {
      setLoadingFile(false);
    }
  };

  // -----------------------------------------------------
  // Breadcrumb
  // -----------------------------------------------------

  const breadcrumb =
    useMemo<
      RepositoryBreadcrumbItem[]
    >(() => {
      if (!selectedPath) {
        return [];
      }

      const parts =
        selectedPath.split("/");

      let current = "";

      return parts.map((part) => {
        current = current
          ? `${current}/${part}`
          : part;

        return {
          name: part,
          path: current,
        };
      });
    }, [selectedPath]);

  // -----------------------------------------------------
  // Search Filter
  // -----------------------------------------------------

  const filteredTree =
    useMemo(() => {
      if (!search.trim()) {
        return tree;
      }

      const keyword =
        search.toLowerCase();

      const filterNodes = (
        nodes: RepositoryTreeNode[],
      ): RepositoryTreeNode[] =>
        nodes
          .map((node) => {
            if (
              node.type === "directory"
            ) {
              const children =
                filterNodes(
                  node.children ?? [],
                );

              if (
                children.length ||
                node.name
                  .toLowerCase()
                  .includes(keyword)
              ) {
                return {
                  ...node,
                  children,
                };
              }

              return null;
            }

            return node.name
              .toLowerCase()
              .includes(keyword)
              ? node
              : null;
          })
          .filter(
            Boolean,
          ) as RepositoryTreeNode[];

      return filterNodes(tree);
    }, [tree, search]);

  // -----------------------------------------------------

  if (loadingTree) {
    return (
      <Paper
        elevation={0}
        sx={{
          height: 700,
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

  if (error) {
    return (
      <Alert severity="error">
        {error}
      </Alert>
    );
  }

  return (
    <Stack spacing={2}>
      <RepositorySearch
        value={search}
        onChange={setSearch}
      />

      <RepositoryBreadcrumb
        items={breadcrumb}
      />

      <Grid
        container
        spacing={2}
      >
        <Grid
          size={{
            xs: 12,
            md: 4,
            lg: 3,
          }}
        >
          <Box
            sx={{
              height: 700,
            }}
          >
            <RepositoryTree
              nodes={filteredTree}
              selectedPath={
                selectedPath
              }
              onSelectFile={
                loadFile
              }
            />
          </Box>
        </Grid>

        <Grid
          size={{
            xs: 12,
            md: 8,
            lg: 9,
          }}
        >
          <Box
            sx={{
              height: 700,
            }}
          >
            <RepositoryFileViewer
              file={
                selectedFile
              }
              loading={
                loadingFile
              }
            />
          </Box>
        </Grid>
      </Grid>
    </Stack>
  );
}