import FolderOutlinedIcon from "@mui/icons-material/FolderOutlined";

import {
    Box,
    Chip,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

import { DirectorySummary } from "../../../types/repository";

interface Props {
    directories: DirectorySummary[];
}

export default function DirectoryCard({
    directories,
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
                Top Directories
            </Typography>

            <Stack spacing={2}>

                {directories.map((directory) => (

                    <Box
                        key={directory.path}
                        display="flex"
                        justifyContent="space-between"
                        alignItems="center"
                    >
                        <Stack
                            direction="row"
                            spacing={1}
                            alignItems="center"
                        >
                            <FolderOutlinedIcon
                                color="primary"
                                fontSize="small"
                            />

                            <Typography variant="body2">
                                {directory.path}
                            </Typography>
                        </Stack>

                        <Chip
                            label={`${directory.fileCount.toLocaleString()} files`}
                            size="small"
                            variant="outlined"
                        />
                    </Box>

                ))}

            </Stack>
        </Paper>
    );
}