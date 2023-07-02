import { DataGrid, GridToolbar } from '@mui/x-data-grid';
import React, { useState, useEffect } from 'react'

const columns = [
    { field: 'country', headerName: 'country', width: 200 },
    { field: 'brand', headerName: 'brand', width: 200 },
    { field: 'product', headerName: 'product', width: 400 },
    { field: 'category', headerName: 'category', width: 200 },
    { field: 'price', headerName: 'price', width: 200 },
    { field: 'loading_date_price', headerName: 'date', width: 200 },
    { field: 'price_eur', headerName: 'price €', width: 200 } ]

const Grid = () => {

    const [tableData, setTableData] = useState([])
    
    useEffect(() => {
        fetch("http://localhost:8000/prices")
        .then((data) => data.json())
        .then((data) => setTableData(data))
    
    }, [])
    
    console.log(tableData)
    
    return (
        <div style={{ height: 600, width: '100%' }}>
        <DataGrid
        rows={tableData}
        columns={columns}
        getRowId={(row) =>  row.product + row.price}
        slots={{ toolbar: GridToolbar }} />
        </div>
    )
    }
    
export default Grid