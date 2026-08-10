import React, { useState } from "react";
import DataTable, { TableColumn } from "react-data-table-component";
import { useMediaQuery } from "react-responsive";
import { DeviceDataTableFilter, DeviceTableFilter, DeviceTableFilterColumn, DeviceTableFilterType } from "../filters/DeviceDataTableFilter";

export interface DeviceRow {
  name: string;
  id: number;
  trailName: string | null;
  weeklyCount: number;
  firmware_version:string;
  batteryStatus: number | null;
  lastUpdated: string | null;
}

interface Props {
  data: DeviceRow[];
  loading: boolean;
  onRowClick?: (device: DeviceRow) => void;
  areaData: Record<string, string[]>;
}

type DeviceType = {
  children: React.ReactNode;
}

const Desktop = ({children}: DeviceType) => {
  const isDesktop = useMediaQuery({ minWidth: 1024 })
  return isDesktop ? children : null
}
const Mobile = ({children}: DeviceType) => {
  const isMobile = useMediaQuery({maxWidth: 1023})
  return isMobile ? children: null
}

const getColumns = (filters: DeviceTableFilter[], setFilters: (filters: DeviceTableFilter[]) => void, validAreas: string[]): TableColumn<DeviceRow>[] => [
  {
    name: <DeviceDataTableFilter
      name="Device Name"
      column={DeviceTableFilterColumn.NAME}
      areaOptions={[]}
      isMobile={false}
      onApply={(filter) => {
        setFilters(
          filter ? [...filters.filter(f => f.column !== DeviceTableFilterColumn.NAME), filter] : filters.filter(f => f.column !== DeviceTableFilterColumn.NAME)
        );
      }}
    />,
    selector: (row) => row.name,
    sortable: true,
    grow: 2,
  },
    {
    name: <DeviceDataTableFilter
      name="Associated Trail"
      column={DeviceTableFilterColumn.TRAIL}
      areaOptions={validAreas}
      isMobile={false}
      onApply={(filter) => {
        setFilters(
          filter ? [...filters.filter(f => f.column !== DeviceTableFilterColumn.TRAIL), filter] : filters.filter(f => f.column !== DeviceTableFilterColumn.TRAIL)
        );
      }}
    />,
    sortable: true,
    cell: (row) => {
        if(row.trailName == null)
            return <span className="text-gray-400">Unassociated</span>;
        else
            return <span>{row.trailName}</span>;
    },
    sortFunction: (a, b) =>
    (a.trailName ?? "").localeCompare(b.trailName ?? ""),
    center: true,
  },
  {
    name: "Weekly Count",
    selector: (row) => row.weeklyCount,
    sortable: true,
    center: true,
  },
  {
    name: "Battery Status",
    center: true,
    cell: (row) => {
      if (row.batteryStatus == null)
        return <span className="text-gray-400">N/A</span>;

      let batteryClass = "";

      if (row.batteryStatus > 50) {
        batteryClass = "text-green-700";
      } else if (row.batteryStatus > 20) {
        batteryClass = "text-orange-600";
      } else {
        batteryClass = "text-red-600";
      }

      return (
        <span className={batteryClass}>
          {row.batteryStatus}%
        </span>
      );
    },
    sortFunction: (a, b) =>
      (a.batteryStatus ?? -1) - (b.batteryStatus ?? -1),
  },
  {
    name: "Last Updated",
    sortable: true,
    center: true,
    cell: (row) => {
    if (!row.lastUpdated) {
      return <span className="text-gray-400">N/A</span>;
    }

    return <span>{row.lastUpdated}</span>;
  },
  sortFunction: (a, b) =>
    (a.lastUpdated ?? "").localeCompare(b.lastUpdated ?? ""),
  },
];

const getColumnsMobile = (filters: DeviceTableFilter[], setFilters: (filters: DeviceTableFilter[]) => void, validAreas: string[]): TableColumn<DeviceRow>[] => [
  {
    name: <DeviceDataTableFilter
      name="Device Name"
      column={DeviceTableFilterColumn.NAME}
      areaOptions={[]}
      isMobile={true}
      onApply={(filter) => {
        setFilters(
          filter ? [...filters.filter(f => f.column !== DeviceTableFilterColumn.NAME), filter] : filters.filter(f => f.column !== DeviceTableFilterColumn.NAME)
        );
      }}
    />,
    selector: (row) => row.name.length > 13 ? `${row.name.slice(0, 13)}...` : row.name,
    sortable: true,
    center: true,
    grow: 1,
    minWidth: "120px",
  },
  {
    name: <DeviceDataTableFilter
      name="Associated Trail"
      column={DeviceTableFilterColumn.TRAIL}
      areaOptions={validAreas}
      isMobile={true}
      onApply={(filter) => {
        setFilters(
          filter ? [...filters.filter(f => f.column !== DeviceTableFilterColumn.TRAIL), filter] : filters.filter(f => f.column !== DeviceTableFilterColumn.TRAIL)
        );
      }}
    />,
    sortable: true,
    cell: (row) => {
        if(row.trailName == null)
            return <span className="text-gray-400">Unassociated</span>;
        else
            return <span>{row.trailName}</span>;
    },
    sortFunction: (a, b) =>
    (a.trailName ?? "").localeCompare(b.trailName ?? ""),
    center: true,
    grow: 1,
    minWidth: "120px",
    compact: true,
  },
  {
    name: "Weekly Count",
    selector: (row) => row.weeklyCount,
    sortable: true,
    center: true,
    grow: 0,
    maxWidth: "50px",
    compact: true,
  }
]

const customStyles = {
  table: {
    style: {
      overflow: "hidden",
    },
  },
  headRow: {
    style: {
      backgroundColor: "#C0D3D1",
      minHeight: "52px",
    },
  },
  headCells: {
    style: {
      fontWeight: 600,
      fontSize: "15px",
      letterSpacing: "0.05em",
    },
  },
  rows: {
    style: {
      fontSize: "15px",
      minHeight: "48px",
      "&:nth-of-type(odd):hover": {
        backgroundColor: "#e3e4e6",
      },
      "&:nth-of-type(even):hover": {
        backgroundColor: "#f7f7f7",
      },
    },
    stripedStyle: {
      backgroundColor: "#edeef0", 
    },
  },
  pagination: {
    style: {
      borderBottomLeftRadius: "0.75rem",
      borderBottomRightRadius: "0.75rem",
    },
  },
};

const customStylesMobile = {
  table: {
    style: {
      overflow: "hidden",
    },
  },
  headRow: {
    style: {
      backgroundColor: "#C0D3D1",
      minHeight: "52px",
    },
  },
  headCells: {
    style: {
      fontWeight: 600,
      fontSize: "12px",
      letterSpacing: "0.05em",
    },
  },
  rows: {
    style: {
      fontSize: "12px",
      minHeight: "48px",
      "&:nth-of-type(odd):hover": {
        backgroundColor: "#e3e4e6",
      },
      "&:nth-of-type(even):hover": {
        backgroundColor: "#f7f7f7",
      },
    },
    stripedStyle: {
      backgroundColor: "#edeef0", 
    },
  },
  pagination: {
    style: {
      borderBottomLeftRadius: "0.75rem",
      borderBottomRightRadius: "0.75rem",
    },
  },
};

const DeviceDataTable: React.FC<Props> = ({ data, loading, onRowClick, areaData }) => {
  const [filters, setFilters] = useState<DeviceTableFilter[]>([]);

  const validAreas: string[] = Object.entries(areaData).filter(([, trails]) => trails.length > 0).map(([name]) => name);

  const filteredData = data.filter((row) => {
    return filters.every((filter) => {
      let value;
      switch(filter.column) {
        case DeviceTableFilterColumn.NAME:
          value = row.name;
          break;
        case DeviceTableFilterColumn.TRAIL:
          value = row.trailName;
          break;
      }

      const rowValue = String(value).toLowerCase();
      const filterValue = filter.value.toLowerCase();

      switch (filter.type) {
        case DeviceTableFilterType.CONTAINS:
          return rowValue.includes(filterValue);
        case DeviceTableFilterType.IS_EQUAL_TO:
          return rowValue === filterValue;
        case DeviceTableFilterType.STARTS_WITH:
          return rowValue.startsWith(filterValue);
        case DeviceTableFilterType.ENDS_WITH:
          return rowValue.endsWith(filterValue);
        case DeviceTableFilterType.ASSOCIATED:
          return row.trailName !== null;
        case DeviceTableFilterType.UNASSOCIATED:
          return row.trailName === null;
        case DeviceTableFilterType.IN_AREA:
          return areaData[filter.value].includes(row.trailName ?? "");
        default:
          return true;
      }
    });
  });

  return (
    <div className="bg-gray-50 shadow-md" data-testid="device-status-table">
      <Desktop>
        <DataTable
          columns={getColumns(filters, setFilters, validAreas)}
          data={filteredData}
          progressPending={loading}
          pagination={true}
          striped
          responsive
          customStyles={customStyles}
          pointerOnHover
          highlightOnHover
          onRowClicked={onRowClick}
          persistTableHead
          noDataComponent={
            <div className="py-6 text-gray-500">
              No devices found.
            </div>
          }
        />
      </Desktop>
      <Mobile>
        <DataTable
        columns={getColumnsMobile(filters, setFilters, validAreas)}
        data={filteredData}
        progressPending={loading}
        pagination={true}
        striped
        responsive
        customStyles={customStylesMobile}
        onRowClicked={onRowClick}
        persistTableHead
        noDataComponent={
          <div className="py-6 text-gray-500">
            No devices found.
          </div>
        }
        />
      </Mobile>
    </div>
  );
};
export default DeviceDataTable;