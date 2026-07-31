import { Grid, Stack } from "@mui/material";

import RepositoryHeader from "./RepositoryHeader";
import RepositoryStats from "./RepositoryStats";
import RepositoryArchitecture from "./RepositoryArchitecture";
import RepositoryRecentFiles from "./RepositoryRecentFiles";
import RepositoryQuickActions from "./RepositoryQuickActions";

import LanguageDistributionCard from "./cards/LanguageDistributionCard";
import DirectoryCard from "./cards/DirectoryCard";
import HealthCard from "./cards/HealthCard";

export default function RepositoryAnalysis() {
    return (
        <Stack spacing={3}>

            <RepositoryHeader />

            <RepositoryStats />

            <Grid container spacing={3}>

                {/* Left Side */}
                <Grid size={{ xs: 12, lg: 8 }}>
                    <RepositoryArchitecture />
                </Grid>

                {/* Right Side */}
                <Grid size={{ xs: 12, lg: 4 }}>
                    <Stack spacing={3}>
                        <LanguageDistributionCard />
                        <DirectoryCard
                            directories={repository.directories}
                        />
                        <HealthCard
                            health={repository.health}
                        />
                    </Stack>
                </Grid>

            </Grid>

            <RepositoryRecentFiles />

            <RepositoryQuickActions />

        </Stack>
    );
}