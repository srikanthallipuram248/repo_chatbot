import { combineReducers } from "@reduxjs/toolkit";

import { aiModeReducer } from "./ai_mode";
import { databaseReducer } from "./database";
import { googleDriveReducer } from "./google_drive";

const rootReducer = combineReducers({
  aiMode: aiModeReducer,

  googleDrive: googleDriveReducer,

  database: databaseReducer,
});

export default rootReducer;