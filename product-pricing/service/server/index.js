// run node index.js to start server
const express = require("express");
const app = express();
const cors = require("cors");
const pool = require("./db");

//Middleware
app.use(cors());
app.use(express.json());

//get all prices
app.get("/prices", async(req, res) => {
    try {
        const prices = await pool.query("SELECT * FROM PUBLIC.F_WEBSITE_PRICES P INNER JOIN PUBLIC.F_WEBSITE_URLS U ON P.URL = U.LOC")
        res.json(prices.rows)
    } catch (err) {
        console.error(err.message)
    }
});

//get prices
app.get("/prices/:country/:brand", async(req, res) => {
    try {
        const { country, brand } = req.params;
        const prices = await pool.query("SELECT * FROM PUBLIC.F_WEBSITE_PRICES P INNER JOIN PUBLIC.F_WEBSITE_URLS U ON P.URL = U.LOC WHERE COUNTRY = $1 AND BRAND = $2", [country, brand])
        res.json(prices.rows)
    } catch (err) {
        console.error(err.message)
    }
});

app.listen(8000,() => {
    console.log("server has started on port 8000")
})
