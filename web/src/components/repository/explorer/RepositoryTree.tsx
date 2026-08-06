import { useMemo, useState } from "react";

import ChevronRightRoundedIcon from "@mui/icons-material/ChevronRightRounded";
import ExpandMoreRoundedIcon from "@mui/icons-material/ExpandMoreRounded";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";
import InsertDriveFileRoundedIcon from "@mui/icons-material/InsertDriveFileRounded";

import {
  Box,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Paper,
  Typography,
} from "@mui/material";

import type {
  RepositoryTreeNode,
} from "@/api/repositoryApi";

interface RepositoryTreeProps {
  nodes: RepositoryTreeNode[];

  selectedPath?: string;

  onSelectFile: (
    node: RepositoryTreeNode,
  ) => void;
}

export default function RepositoryTree({
  nodes,
  selectedPath,
  onSelectFile,
}: RepositoryTreeProps) {
  if (!nodes.length) {
    return (
      <Paper
        elevation={0}
        sx={{
          borderRadius: 4,
          border: "1px solid #E5E7EB",
          p: 3,
          height: "100%",
        }}
      >
        <Typography color="text.secondary">
          Repository tree is empty.
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper
      elevation={0}
      sx={{
        borderRadius: 4,
        border: "1px solid #E5E7EB",
        height: "100%",
        overflow: "auto",
      }}
    >
      <List dense disablePadding>
        {nodes.map((node) => (
          <TreeNode
            key={node.path}
            node={node}
            level={0}
            selectedPath={selectedPath}
            onSelectFile={onSelectFile}
          />
        ))}
      </List>
    </Paper>
  );
}

interface TreeNodeProps {
  node: RepositoryTreeNode;

  level: number;

  selectedPath?: string;

  onSelectFile: (
    node: RepositoryTreeNode,
  ) => void;
}

function TreeNode({
  node,
  level,
  selectedPath,
  onSelectFile,
}: TreeNodeProps) {
  const [expanded, setExpanded] = useState(
    level < 1 && !!node.children?.length,
  );

  const isDirectory =
    node.type === "directory";

  const hasChildren =
    node.hasChildren ??
    !!node.children?.length;

  const paddingLeft = useMemo(
    () => 2 + level * 2,
    [level],
  );

  return (
    <>
      <ListItemButton
        selected={
          selectedPath === node.path
        }
        onClick={() => {
          if (isDirectory) {
            setExpanded(!expanded);
            return;
          }

          onSelectFile(node);
        }}
        sx={{
          pl: paddingLeft,
          py: 0.5,

          "&.Mui-selected": {
            bgcolor: "#E3F2FD",
          },
        }}
      >
        <ListItemIcon
          sx={{
            minWidth: 30,
          }}
        >
          {isDirectory ? (
            expanded ? (
              <ExpandMoreRoundedIcon
                fontSize="small"
              />
            ) : (
              <ChevronRightRoundedIcon
                fontSize="small"
              />
            )
          ) : (
            <Box
              sx={{
                width: 24,
              }}
            />
          )}
        </ListItemIcon>

        <ListItemIcon
          sx={{
            minWidth: 34,
          }}
        >
          {isDirectory ? (
            expanded ? (
              <FolderRoundedIcon color="warning" />
            ) : (
              <FolderRoundedIcon color="action" />
            )
          ) : (
            <InsertDriveFileRoundedIcon
              color="primary"
            />
          )}
        </ListItemIcon>

        <ListItemText
          primary={node.name}
          secondary={
            !isDirectory && node.language
              ? node.language
              : undefined
          }
        />
      </ListItemButton>

      {expanded &&
        hasChildren && (
          <List disablePadding dense>
            {node.children!.map(
              (child) => (
                <TreeNode
                  key={child.path}
                  node={child}
                  level={level + 1}
                  selectedPath={
                    selectedPath
                  }
                  onSelectFile={
                    onSelectFile
                  }
                />
              ),
            )}
          </List>
        )}
    </>
  );
}