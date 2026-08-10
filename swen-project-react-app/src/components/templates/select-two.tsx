import { useState, useEffect, useRef } from "react";
import { ChevronDownIcon } from "lucide-react";

// Very similar to select component, but works in filter popup. Styling mostly stolen from select component to match other Selects

interface SelectTwoProps {
  value: string;
  options: string[];
  onChange: (value: string) => void;
}

function SelectTwo({ value, options, onChange }: SelectTwoProps) {
  const [open, setOpen] = useState(false);
  const selectRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleOutsideClick = (event: MouseEvent) => {
      if (selectRef.current && !selectRef.current.contains(event.target as Node)) 
        setOpen(false);
    };

    document.addEventListener("mousedown", handleOutsideClick);

    return () => {
      document.removeEventListener("mousedown", handleOutsideClick);
    };
  }, []);

  return (
    <div className="relative w-fit" ref={selectRef}>
      <button
        type="button"
        className="flex w-full min-w-37.5 max-w-55 items-center justify-between gap-2 rounded-md border border-input bg-white px-3 py-2 text-sm whitespace-nowrap shadow-xs transition-[color,box-shadow] outline-none focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:border-destructive aria-invalid:ring-destructive/20 data-placeholder:text-muted-foreground h-9"
        onClick={() => setOpen(!open)}
      >
        <span className="invisible">
          {options.reduce((a, b) => (a.length > b.length ? a : b))}
        </span>
        <span className="absolute left-3">
          {value}
        </span>
        <ChevronDownIcon className="size-4 opacity-50" />
      </button>

      {open && (
        <div className="mt-1 w-full absolute z-50 min-w-32 max-w-50 overflow-x-hidden overflow-y-auto rounded-md border bg-popover text-popover-foreground shadow-md">
          {options.map((option) => (
            <button
              key={option}
              type="button"
              className="relative flex w-full max-w-50 cursor-default items-center gap-2 rounded-sm px-2 py-1.5 text-sm outline-hidden select-none hover:bg-accent hover:text-accent-foreground"
              onClick={() => {
                onChange(option);
                setOpen(false);
              }}
            >
              {option}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export {
  SelectTwo
}