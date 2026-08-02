import { Alert, Box, Container } from "@mui/material";

import { useParams } from "react-router-dom";

import RepositoryAnalysis from "@/components/repository/RepositoryAnalysis";

export default function RepositoryPage() {
  const { repositoryId } = useParams<{
    repositoryId: string;
  }>();

  if (!repositoryId) {
    return (
      <Container maxWidth="xl">
        <Box py={5}>
          <Alert severity="error">
            Repository ID is missing.
          </Alert>
        </Box>
      </Container>
    );
  }

  return (
    <Container
      maxWidth="xl"
      sx={{
        py: 4,
      }}
    >
      <RepositoryAnalysis
        repositoryId={repositoryId}
      />
    </Container>
  );
}