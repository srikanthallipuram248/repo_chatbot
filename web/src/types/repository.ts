export interface RepositoryInfo {
    id: string;

    name: string;

    branch: string;

    commit: string;

    language: string;

    isPrivate: boolean;

    url?: string;

    description?: string;

    owner?: string;

    updatedAt: string;
}

// ------------------------------------------------------
// Statistics
// ------------------------------------------------------

export interface RepositoryStats {
    files: number;

    directories: number;

    linesOfCode: number;

    functions: number;

    classes: number;

    apis: number;

    tests: number;

    controllers: number;

    services: number;

    models: number;

    routes: number;

    middlewares: number;

    components: number;

    views: number;
}

// ------------------------------------------------------
// Languages
// ------------------------------------------------------

export interface LanguageDistribution {
    language: string;

    percentage: number;

    files?: number;

    linesOfCode?: number;
}

// ------------------------------------------------------
// Directories
// ------------------------------------------------------

export interface DirectorySummary {
    path: string;

    fileCount: number;

    linesOfCode?: number;
}

// ------------------------------------------------------
// Health
// ------------------------------------------------------

export interface HealthMetrics {
    overallScore: number;

    security: number;

    codeQuality: number;

    testCoverage: number;

    maintainability: number;

    hasReadme?: boolean;

    hasLicense?: boolean;

    hasCi?: boolean;

    hasDocker?: boolean;

    hasGitignore?: boolean;

    binaryFiles?: number;

    averageFileSize?: number;

    largestFileSize?: number;
}

// ------------------------------------------------------
// Repository Structure
// ------------------------------------------------------

export interface ArchitectureNode {
    id: string;

    name: string;

    type:
        | "framework"
        | "service"
        | "database"
        | "module"
        | "technology"
        | "library"
        | "other";
}

// ------------------------------------------------------
// Recent Files
// ------------------------------------------------------

export interface RecentFile {
    path: string;

    language: string;

    lastModified: string;

    size?: number;

    commitId?: string;

    author?: string;
}

// ------------------------------------------------------
// Quick Actions
// ------------------------------------------------------

export interface QuickAction {
    id: string;

    title: string;

    prompt: string;

    type:
        | "search"
        | "api"
        | "architecture"
        | "database"
        | "security"
        | "report"
        | "custom";
}

// ------------------------------------------------------
// Repository Analysis
// ------------------------------------------------------

export interface RepositoryAnalysisData {
    repository: RepositoryInfo;

    stats: RepositoryStats;

    languages: LanguageDistribution[];

    directories: DirectorySummary[];

    architecture: ArchitectureNode[];

    health: HealthMetrics;

    recentFiles: RecentFile[];

    quickActions: QuickAction[];

    createdAt?: string;

    indexedAt?: string;

    totalSize?: number;
}

// ------------------------------------------------------
// Repository Explorer
// ------------------------------------------------------

export interface RepositoryTreeNode {
    id: string;

    name: string;

    path: string;

    type: "file" | "directory";

    extension?: string;

    language?: string;

    size?: number;

    children?: RepositoryTreeNode[];

    hasChildren?: boolean;
}

export interface RepositoryFileContent {
    path: string;

    name: string;

    extension: string;

    language: string;

    size: number;

    content: string;

    checksum?: string;

    lastModified?: string;
}

export interface RepositoryBreadcrumbItem {
    name: string;

    path: string;
}

export interface RepositorySearchResult {
    path: string;

    name: string;

    type: "file" | "directory";

    language?: string;
}

export interface RepositoryArchitectureNode {
    id: string;

    label: string;

    type: string;

    children?: RepositoryArchitectureNode[];
}

export interface RepositoryDependencyNode {
    id: string;

    source: string;

    target: string;

    dependencyType?: string;
}

export interface RepositorySymbol {
    name: string;

    type:
        | "class"
        | "function"
        | "method"
        | "interface"
        | "enum"
        | "variable";

    file: string;

    line: number;
}