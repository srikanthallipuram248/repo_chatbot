import SearchRoundedIcon from "@mui/icons-material/SearchRounded";
import ClearRoundedIcon from "@mui/icons-material/ClearRounded";

import {
  IconButton,
  InputAdornment,
  Paper,
  TextField,
} from "@mui/material";

interface RepositorySearchProps {
  value: string;

  loading?: boolean;

  placeholder?: string;

  onChange: (
    value: string,
  ) => void;
}

export default function RepositorySearch({
  value,
  loading = false,
  placeholder = "Search files, folders...",
  onChange,
}: RepositorySearchProps) {
  return (
    <Paper
      elevation={0}
      sx={{
        p: 2,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
      }}
    >
      <TextField
        fullWidth
        size="small"
        value={value}
        disabled={loading}
        placeholder={placeholder}
        onChange={(event) =>
          onChange(event.target.value)
        }
        InputProps={{
          startAdornment: (
            <InputAdornment position="start">
              <SearchRoundedIcon
                color="action"
              />
            </InputAdornment>
          ),

          endAdornment: value ? (
            <InputAdornment position="end">
              <IconButton
                size="small"
                onClick={() =>
                  onChange("")
                }
              >
                <ClearRoundedIcon />
              </IconButton>
            </InputAdornment>
          ) : undefined,
        }}
      />
    </Paper>
  );
}