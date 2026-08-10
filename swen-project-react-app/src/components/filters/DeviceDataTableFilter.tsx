import { useState, useEffect, useRef } from "react";
import { EllipsisVertical } from "lucide-react";
import { createPortal } from "react-dom";
import { SelectTwo } from "../templates/select-two";

enum DeviceTableFilterColumn {
  NAME,
  TRAIL
}

interface DeviceTableFilter {
  column: DeviceTableFilterColumn;
  type: DeviceTableFilterType | null;
  value: string;
}

interface FilterProps {
  name: string;
  column: DeviceTableFilterColumn;
  onApply: (filter: DeviceTableFilter) => void;
  areaOptions: string[];
  isMobile: boolean;
}

enum DeviceTableFilterType {
  CONTAINS = "Contains",
  IS_EQUAL_TO = "Is Equal To",
  STARTS_WITH = "Starts With",
  ENDS_WITH = "Ends With",
  ASSOCIATED = "Associated",
  UNASSOCIATED = "Unassociated",
  IN_AREA = "In Area"
}

function DeviceDataTableFilter({name, column, onApply, areaOptions, isMobile}: FilterProps) {
  const filterSvgRef = useRef<SVGSVGElement>(null);
  const filterDivRef = useRef<HTMLDivElement>(null);
  const [filterPosition, setFilterPosition] = useState({ x: 0, y: 0 });
  const [showFilter, setShowFilter] = useState(false);

  const [selectedFilterType, setSelectedFilterType] = useState<DeviceTableFilterType>(DeviceTableFilterType.CONTAINS);
  const [filterInput, setFilterInput] = useState<string>("");
  const [selectedArea, setSelectedArea] = useState<string>("");

  const filterOptions: DeviceTableFilterType[] = [DeviceTableFilterType.CONTAINS, DeviceTableFilterType.IS_EQUAL_TO, DeviceTableFilterType.STARTS_WITH, DeviceTableFilterType.ENDS_WITH];
  if (column === DeviceTableFilterColumn.TRAIL)
    filterOptions.push(DeviceTableFilterType.ASSOCIATED, DeviceTableFilterType.UNASSOCIATED, DeviceTableFilterType.IN_AREA);

  useEffect(() => {
    if (!showFilter) return;

    const handleOutsideClick = (event: MouseEvent) => {
      const target = event.target as HTMLElement;

    if (!filterDivRef.current?.contains(target) && !filterSvgRef.current?.contains(target))
      setShowFilter(false);
    };

    document.addEventListener("mousedown", handleOutsideClick);

    return () => {
      document.removeEventListener("mousedown", handleOutsideClick);
    };
  }, [showFilter]);

  return (
    <div className="flex items-center">
      {name}
      <div className="relative">
        <EllipsisVertical className="p-1"
          ref={filterSvgRef}
          onClick={(e) => {
            e.stopPropagation();
            const rect = e.currentTarget.getBoundingClientRect();
            setFilterPosition({
              x: rect.left + rect.width / 2,
              y: rect.top,
            });
            setShowFilter(!showFilter);
          }}
        />
      </div>
      {showFilter &&
        createPortal(
          <>
            {isMobile && (<>
              <div className="fixed top-0 inset-x-0 z-1000 flex items-center justify-center bg-black/50 h-24"></div>
              <div className="fixed inset-0 z-49 flex items-center justify-center bg-black/50"></div>
              <div className="fixed bottom-0 inset-x-0 h-24 z-1000 flex items-center justify-center bg-black/50"></div>
            </>)}
            <div
              className="absolute! z-50 bg-[#e9f2f1] text-[rgba(0,0,0,0.87)] rounded-xl px-3 py-2 w-fit min-w-50 flex flex-col items-center gap-2 lg:border-3 border-black"
              style={{
                left: isMobile ? "50%" : filterPosition.x,
                top: filterPosition.y + 35,
                transform: "translate(-50%)",
              }}
              ref={filterDivRef}
              onClick={(e) => e.stopPropagation()}
            >
              {!isMobile && (<>
              <div className="absolute left-1/2 bottom-full -translate-x-1/2"
                style={{
                  borderLeft: "30px solid transparent",
                  borderRight: "30px solid transparent",
                  borderBottom: "15px solid black",
                }}
              />
              <div className="absolute left-1/2 bottom-full -translate-x-1/2 translate-y-1/32"
                style={{
                  borderLeft: "24px solid transparent",
                  borderRight: "24px solid transparent",
                  borderBottom: "12px solid #e9f2f1",
                }}
              />
              </>)}
              <strong>{name}:</strong>
              <SelectTwo
                value={selectedFilterType}
                options={filterOptions}
                onChange={(value) => setSelectedFilterType(value as DeviceTableFilterType)}
              />
              {[DeviceTableFilterType.CONTAINS, DeviceTableFilterType.IS_EQUAL_TO, DeviceTableFilterType.STARTS_WITH, DeviceTableFilterType.ENDS_WITH].includes(selectedFilterType) && (
                <input
                className="bg-white flex w-37.5 items-center justify-between gap-2 rounded-md border border-input px-3 py-2 text-sm whitespace-nowrap shadow-xs transition-[color,box-shadow] outline-none disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:border-destructive aria-invalid:ring-destructive/20 data-placeholder:text-muted-foreground h-9"
                type="text"
                value={filterInput}
                onChange={(e) => setFilterInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    onApply({
                      column,
                      type: selectedFilterType,
                      value: selectedFilterType === DeviceTableFilterType.IN_AREA ? selectedArea : filterInput,
                    });
                    setShowFilter(false);
                  }
                }}
                placeholder="Enter Filter String"
                autoComplete="off"
              />
              )}
              {selectedFilterType === DeviceTableFilterType.IN_AREA && (
                <SelectTwo
                  value={selectedArea ? selectedArea : "Select An Area"}
                  options={areaOptions}
                  onChange={(value) => setSelectedArea(value)}
                />
              )}
              <div className="flex justify-between w-full">
                <button
                  className="flex w-fit items-center justify-between gap-2 rounded-md border border-input bg-red-500 px-3 py-2 text-sm h-9 font-bold"
                  onClick={() => {
                    onApply({column, type: null, value:""});
                    setShowFilter(false);
                    setFilterInput("");
                    setSelectedArea("");
                  }}
                >
                  Clear
                </button>
                <button
                  className="flex w-fit items-center justify-between gap-2 rounded-md border border-input bg-yellow-green px-3 py-2 text-sm h-9 font-bold"
                  onClick={() => {
                    onApply({
                      column,
                      type: selectedFilterType,
                      value: selectedFilterType === DeviceTableFilterType.IN_AREA ? selectedArea : filterInput,
                    });
                    setShowFilter(false);
                  }}
                >
                  Apply
                </button>
              </div>
            </div>
          </>,
        document.body)
      }
    </div>
  );
}

export {
  DeviceDataTableFilter,
  DeviceTableFilterColumn,
  DeviceTableFilterType
}

export type {
  DeviceTableFilter
}