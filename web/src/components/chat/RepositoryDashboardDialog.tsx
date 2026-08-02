import {
  Dialog,
  DialogContent,
  DialogTitle,
  IconButton,
} from "@mui/material";

import CloseIcon from "@mui/icons-material/Close";

import RepositoryAnalysis from "@/components/repository/RepositoryAnalysis";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

interface RepositoryDashboardDialogProps {
  open: boolean;

  dashboard: RepositoryDashboardResponse | null;

  onClose: () => void;
}

export default function RepositoryDashboardDialog({
  open,
  dashboard,
  onClose,
}: RepositoryDashboardDialogProps) {

  if (!dashboard) {
    return null;
  }

  return (
    <Dialog
      open={open}
      onClose={onClose}
      fullWidth
      maxWidth="xl"
      scroll="paper"
    >
      <DialogTitle
        sx={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        Repository Dashboard

        <IconButton
          onClick={onClose}
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>

      <DialogContent dividers>

        <RepositoryAnalysis
          repositoryId={
            dashboard.repository.id
          }
        />

      </DialogContent>

    </Dialog>
  );
}