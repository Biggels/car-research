import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
  createColumnHelper,
  type SortingState,
} from '@tanstack/react-table';
import { useState } from 'react';
import type { VehicleSummary } from '@/lib/types';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Checkbox } from '@/components/ui/checkbox';

const columnHelper = createColumnHelper<VehicleSummary>();

interface VehicleTableProps {
  vehicles: VehicleSummary[];
  selectedIds: number[];
  onSelectionChange: (ids: number[]) => void;
  onVehicleClick: (id: number) => void;
}

export function VehicleTable({ vehicles, selectedIds, onSelectionChange, onVehicleClick }: VehicleTableProps) {
  const [sorting, setSorting] = useState<SortingState>([]);

  const columns = [
    columnHelper.display({
      id: 'select',
      header: () => null,
      cell: ({ row }) => (
        <Checkbox
          checked={selectedIds.includes(row.original.id)}
          onCheckedChange={(checked) => {
            if (checked) {
              onSelectionChange([...selectedIds, row.original.id].slice(0, 4));
            } else {
              onSelectionChange(selectedIds.filter(id => id !== row.original.id));
            }
          }}
        />
      ),
    }),
    columnHelper.accessor('year', { header: 'Year' }),
    columnHelper.accessor('make', { header: 'Make' }),
    columnHelper.accessor('model', { header: 'Model' }),
    columnHelper.accessor('trim', { header: 'Trim' }),
    columnHelper.accessor('powertrain', {
      header: 'Powertrain',
      cell: (info) => info.getValue().toUpperCase()
    }),
    columnHelper.accessor('msrp', {
      header: 'MSRP',
      cell: (info) => info.getValue() ? `$${info.getValue()?.toLocaleString()}` : '—'
    }),
    columnHelper.accessor('mpg_combined', {
      header: 'MPG',
      cell: (info) => info.getValue() ?? '—'
    }),
    columnHelper.accessor('nhtsa_overall', {
      header: 'Safety',
      cell: (info) => info.getValue() ? `${info.getValue()}★` : '—'
    }),
  ];

  const table = useReactTable({
    data: vehicles,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  return (
    <Table>
      <TableHeader>
        {table.getHeaderGroups().map(headerGroup => (
          <TableRow key={headerGroup.id}>
            {headerGroup.headers.map(header => (
              <TableHead
                key={header.id}
                onClick={header.column.getToggleSortingHandler()}
                className="cursor-pointer select-none"
              >
                {flexRender(header.column.columnDef.header, header.getContext())}
                {{
                  asc: ' ↑',
                  desc: ' ↓',
                }[header.column.getIsSorted() as string] ?? null}
              </TableHead>
            ))}
          </TableRow>
        ))}
      </TableHeader>
      <TableBody>
        {table.getRowModel().rows.map(row => (
          <TableRow
            key={row.id}
            onClick={() => onVehicleClick(row.original.id)}
            className="cursor-pointer hover:bg-muted"
          >
            {row.getVisibleCells().map(cell => (
              <TableCell key={cell.id} onClick={e => cell.column.id === 'select' && e.stopPropagation()}>
                {flexRender(cell.column.columnDef.cell, cell.getContext())}
              </TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
