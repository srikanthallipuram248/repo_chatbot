import BarChart from "./BarChart";
import LineChart from "./LineChart";
import PieChart from "./PieChart";

interface Props {
  type:
    | "bar"
    | "line"
    | "pie"
    | "area"
    | "table";

  title?: string;

  subtitle?: string;

  data: any[];

  loading?: boolean;
}

export default function ChartRenderer({
  type,
  title,
  subtitle,
  data,
  loading,
}: Props) {
  switch (type) {
    case "line":
      return (
        <LineChart
          title={title}
          subtitle={subtitle}
          data={data}
          loading={loading}
        />
      );

    case "pie":
      return (
        <PieChart
          title={title}
          subtitle={subtitle}
          data={data}
          loading={loading}
        />
      );

    case "bar":
    default:
      return (
        <BarChart
          title={title}
          subtitle={subtitle}
          data={data}
          loading={loading}
        />
      );
  }
}