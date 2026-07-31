import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import PublicIcon from "@mui/icons-material/Public";
import LockOutlinedIcon from "@mui/icons-material/LockOutlined";

import {
    Avatar,
    Box,
    Button,
    Chip,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

import { RepositoryInfo } from "../../types/repository";

interface Props {
    repository: RepositoryInfo;
    onOpenRepository?: () => void;
}

export default function RepositoryHeader({
    repository,
    onOpenRepository,
}: Props) {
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
            <Stack
                direction={{ xs: "column", md: "row" }}
                justifyContent="space-between"
                spacing={3}
            >
                <Stack spacing={2} flex={1}>

                    <Stack
                        direction="row"
                        spacing={2}
                        alignItems="center"
                    >
                        <Avatar
                            sx={{
                                bgcolor: "primary.main",
                                width: 52,
                                height: 52,
                            }}
                        >
                            {repository.isPrivate ? (
                                <LockOutlinedIcon />
                            ) : (
                                <PublicIcon />
                            )}
                        </Avatar>

                        <Box>

                            <Stack
                                direction="row"
                                spacing={1}
                                alignItems="center"
                                flexWrap="wrap"
                            >
                                <Typography
                                    variant="h5"
                                    fontWeight={700}
                                >
                                    {repository.name}
                                </Typography>

                                <Chip
                                    size="small"
                                    label={
                                        repository.isPrivate
                                            ? "Private"
                                            : "Public"
                                    }
                                    color={
                                        repository.isPrivate
                                            ? "warning"
                                            : "success"
                                    }
                                />
                            </Stack>

                            <Typography color="text.secondary">
                                {repository.description || "No description available"}
                            </Typography>

                        </Box>
                    </Stack>

                    <Stack
                        direction="row"
                        spacing={3}
                        flexWrap="wrap"
                        useFlexGap
                    >
                        <Typography variant="body2">
                            🌿 {repository.branch}
                        </Typography>

                        <Typography variant="body2">
                            {repository.commit}
                        </Typography>

                        <Typography variant="body2">
                            {repository.language}
                        </Typography>

                        {repository.owner && (
                            <Typography variant="body2">
                                👤 {repository.owner}
                            </Typography>
                        )}

                        <Typography variant="body2">
                            Updated {repository.updatedAt}
                        </Typography>
                    </Stack>

                </Stack>

                <Button
                    variant="contained"
                    endIcon={<OpenInNewIcon />}
                    onClick={onOpenRepository}
                    disabled={!repository.url}
                >
                    Open Repository
                </Button>

            </Stack>
        </Paper>
    );
}