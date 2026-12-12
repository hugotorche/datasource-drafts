// run node index.js to start server
const express = require("express");
const app = express();
const cors = require("cors");
const pool = require("./db");

//Middleware
app.use(cors({ origin: "http://localhost:3000" }));
app.use(express.json());

//get all prices
app.get("/prices", async(req, res) => {
    try {
        const prices = await pool.query("SELECT * FROM PUBLIC.F_WEBSITE_PRICES P INNER JOIN PUBLIC.F_WEBSITE_URLS U ON P.URL = U.LOC")
        res.json(prices.rows)
    } catch (err) {
        console.error(err.message)
        res.status(500).json({ error: "query failed" })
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
        res.status(500).json({ error: "query failed" })
    }
});

app.listen(8000, "127.0.0.1", () => {
    console.log("server has started on 127.0.0.1:8000")
})
