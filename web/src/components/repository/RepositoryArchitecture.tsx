import AccountTreeOutlinedIcon from "@mui/icons-material/AccountTreeOutlined";
import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutline";

import {
    Box,
    Chip,
    Divider,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

const architecture = [
    "React + Vite",
    "FastAPI",
    "LangGraph + OpenAI",
    "Hybrid Search",
    "Qdrant",
    "PostgreSQL",
];

const modules = [
    "Authentication",
    "AI Chat",
    "Repository Analysis",
    "Documents",
    "Google Drive",
];

const techStack = [
    "React",
    "TypeScript",
    "FastAPI",
    "PostgreSQL",
    "Qdrant",
    "Redis",
    "Docker",
];

export default function RepositoryArchitecture() {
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
                Architecture Overview
            </Typography>

            <Stack spacing={2}>

                {architecture.map((item, index) => (

                    <Stack
                        key={item}
                        alignItems="center"
                        spacing={1}
                    >
                        <Chip
                            icon={<AccountTreeOutlinedIcon />}
                            label={item}
                            color="primary"
                            variant="outlined"
                        />

                        {index !== architecture.length - 1 && (
                            <Typography
                                color="text.secondary"
                                fontSize={20}
                            >
                                ↓
                            </Typography>
                        )}
                    </Stack>

                ))}

            </Stack>

            <Divider sx={{ my: 4 }} />

            <Typography
                variant="subtitle1"
                fontWeight={600}
                mb={2}
            >
                Repository Modules
            </Typography>

            <Stack
                direction="row"
                spacing={1}
                flexWrap="wrap"
                useFlexGap
            >
                {modules.map((module) => (
                    <Chip
                        key={module}
                        icon={<CheckCircleOutlineIcon />}
                        label={module}
                        color="success"
                        variant="outlined"
                    />
                ))}
            </Stack>

            <Divider sx={{ my: 4 }} />

            <Typography
                variant="subtitle1"
                fontWeight={600}
                mb={2}
            >
                Technology Stack
            </Typography>

            <Stack
                direction="row"
                spacing={1}
                flexWrap="wrap"
                useFlexGap
            >
                {techStack.map((tech) => (
                    <Chip
                        key={tech}
                        label={tech}
                    />
                ))}
            </Stack>

        </Paper>
    );
}