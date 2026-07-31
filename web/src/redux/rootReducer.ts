import { combineReducers } from "@reduxjs/toolkit";

import { googleDriveReducer } from "./google_drive";
import { aiModeReducer } from "./ai_mode";

const rootReducer = combineReducers({
    googleDrive: googleDriveReducer,
    aiMode: aiModeReducer,
});

export default rootReducer;