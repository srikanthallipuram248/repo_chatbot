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

export interface RepositoryStats {
    files: number;
    linesOfCode: number;
    functions: number;
    classes: number;
    apis: number;
    tests: number;
}

export interface LanguageDistribution {
    language: string;
    percentage: number;
    files?: number;
    linesOfCode?: number;
}

export interface DirectorySummary {
    path: string;
    fileCount: number;
    linesOfCode?: number;
}

export interface HealthMetrics {
    overallScore: number;
    security: number;
    codeQuality: number;
    testCoverage: number;
    maintainability: number;
}

export interface ArchitectureNode {
    id: string;
    name: string;
    type: string;
    parentId?: string;
}

export interface RecentFile {
    path: string;
    language: string;
    lastModified: string;
    size?: number;
}

export interface QuickAction {
    id: string;
    title: string;
    prompt: string;
    icon?: string;
}

export interface RepositoryAnalysisData {
    repository: RepositoryInfo;

    stats: RepositoryStats;

    languages: LanguageDistribution[];

    directories: DirectorySummary[];

    architecture: ArchitectureNode[];

    health: HealthMetrics;

    recentFiles: RecentFile[];

    quickActions: QuickAction[];
}