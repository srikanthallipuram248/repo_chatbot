import Grid from "@mui/material/Grid";
import Stack from "@mui/material/Stack";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

import RepositoryArchitecture from "./RepositoryArchitecture";
import RepositoryHeader from "./RepositoryHeader";
import RepositoryStats from "./RepositoryStats";

import DirectoryCard from "./cards/DirectoryCard";
import HealthCard from "./cards/HealthCard";
import LanguageDistributionCard from "./cards/LanguageDistributionCard";

interface RepositoryOverviewProps {
  repository: RepositoryDashboardResponse;
}

export default function RepositoryOverview({
  repository,
}: RepositoryOverviewProps) {
  return (
    <Stack spacing={3}>
      <RepositoryHeader
        repository={repository.repository}
      />

      <RepositoryStats
        statistics={repository.statistics}
      />

      <Grid
        container
        spacing={3}
      >
        <Grid
          size={{
            xs: 12,
            lg: 4,
          }}
        >
          <Stack spacing={3}>
            <RepositoryArchitecture
              architecture={
                repository.architecture
              }
            />

            <HealthCard
              health={
                repository.health
              }
            />
          </Stack>
        </Grid>

        <Grid
          size={{
            xs: 12,
            lg: 8,
          }}
        >
          <Stack spacing={3}>
            <LanguageDistributionCard
              languages={
                repository.languages
              }
            />

            <DirectoryCard
                architecture={
                    repository.architecture
                }
            />
          </Stack>
        </Grid>
      </Grid>
    </Stack>
  );
}