import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";

import {
    Box,
    Chip,
    Divider,
    List,
    ListItemButton,
    ListItemIcon,
    ListItemText,
    Paper,
    Typography,
} from "@mui/material";

const files = [
    {
        name: "document_service.py",
        type: "Python",
        updated: "2 min ago",
    },
    {
        name: "repository_service.py",
        type: "Python",
        updated: "8 min ago",
    },
    {
        name: "chat_router.py",
        type: "Python",
        updated: "15 min ago",
    },
    {
        name: "RepositoryAnalysis.tsx",
        type: "React",
        updated: "18 min ago",
    },
    {
        name: "RepositoryStats.tsx",
        type: "React",
        updated: "21 min ago",
    },
];

export default function RepositoryRecentFiles() {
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
                mb={2}
            >
                Recent Files
            </Typography>

            <List disablePadding>

                {files.map((file, index) => (

                    <Box key={file.name}>

                        <ListItemButton>

                            <ListItemIcon>
                                <DescriptionOutlinedIcon color="primary" />
                            </ListItemIcon>

                            <ListItemText
                                primary={file.name}
                                secondary={file.updated}
                            />

                            <Chip
                                label={file.type}
                                size="small"
                                sx={{ mr: 2 }}
                            />

                            <ChevronRightIcon />

                        </ListItemButton>

                        {index !== files.length - 1 && (
                            <Divider />
                        )}

                    </Box>

                ))}

            </List>

        </Paper>
    );
}