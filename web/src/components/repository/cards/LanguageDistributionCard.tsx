import {
    Box,
    LinearProgress,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

import { LanguageDistribution } from "../../../types/repository";

interface Props {
    languages: LanguageDistribution[];
}

export default function LanguageDistributionCard({
    languages,
}: Props) {
    return (
        <Paper
            elevation={0}
            sx={{
                p: 3,
                borderRadius: 3,
                border: "1px solid",
                borderColor: "divider",
                height: "100%",
            }}
        >
            <Typography
                variant="h6"
                fontWeight={600}
                mb={3}
            >
                Top Languages
            </Typography>

            <Stack spacing={2}>
                {languages.map((language) => (
                    <Box key={language.language}>

                        <Stack
                            direction="row"
                            justifyContent="space-between"
                            mb={0.5}
                        >
                            <Typography variant="body2">
                                {language.language}
                            </Typography>

                            <Typography
                                variant="body2"
                                color="text.secondary"
                            >
                                {language.percentage}%
                            </Typography>
                        </Stack>

                        <LinearProgress
                            variant="determinate"
                            value={language.percentage}
                            sx={{
                                height: 8,
                                borderRadius: 10,
                            }}
                        />

                    </Box>
                ))}
            </Stack>
        </Paper>
    );
}