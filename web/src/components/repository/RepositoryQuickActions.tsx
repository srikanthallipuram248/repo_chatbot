import SearchIcon from "@mui/icons-material/Search";
import ApiIcon from "@mui/icons-material/Api";
import AccountTreeIcon from "@mui/icons-material/AccountTree";
import StorageIcon from "@mui/icons-material/Storage";
import SecurityIcon from "@mui/icons-material/Security";
import AssessmentIcon from "@mui/icons-material/Assessment";

import {
    Button,
    Grid,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

const actions = [
    {
        title: "Search Repository",
        icon: <SearchIcon />,
        prompt: "Search repository",
    },
    {
        title: "API Endpoints",
        icon: <ApiIcon />,
        prompt: "List all API endpoints",
    },
    {
        title: "Architecture",
        icon: <AccountTreeIcon />,
        prompt: "Explain repository architecture",
    },
    {
        title: "Database Schema",
        icon: <StorageIcon />,
        prompt: "Show database schema",
    },
    {
        title: "Authentication",
        icon: <SecurityIcon />,
        prompt: "Explain authentication flow",
    },
    {
        title: "Generate Report",
        icon: <AssessmentIcon />,
        prompt: "Generate repository report",
    },
];

interface Props {
    onActionClick?: (prompt: string) => void;
}

export default function RepositoryQuickActions({
    onActionClick,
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
            <Typography
                variant="h6"
                fontWeight={600}
                mb={3}
            >
                Quick Actions
            </Typography>

            <Grid container spacing={2}>

                {actions.map((action) => (

                    <Grid
                        key={action.title}
                        size={{ xs: 12, sm: 6, md: 4 }}
                    >
                        <Button
                            fullWidth
                            variant="outlined"
                            sx={{
                                justifyContent: "flex-start",
                                p: 2,
                                borderRadius: 3,
                                textTransform: "none",
                                minHeight: 70,
                            }}
                            startIcon={action.icon}
                            onClick={() =>
                                onActionClick?.(action.prompt)
                            }
                        >
                            <Stack
                                alignItems="flex-start"
                            >
                                <Typography
                                    fontWeight={600}
                                >
                                    {action.title}
                                </Typography>

                                <Typography
                                    variant="caption"
                                    color="text.secondary"
                                >
                                    {action.prompt}
                                </Typography>
                            </Stack>
                        </Button>
                    </Grid>

                ))}

            </Grid>
        </Paper>
    );
}