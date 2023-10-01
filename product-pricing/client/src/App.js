// run npm start to run app
import React, { Fragment } from "react";
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ResponsiveAppBar } from "./components/bar";
import HomePage from './HomePage';
import DataPage from './DataPage';
import './App.css';

function App() {
  return (
  <Router>
    <Fragment>
        <div>
          <ResponsiveAppBar />
        </div>
          <Routes>
            <Route path="/home" element={<HomePage />} />
            <Route path="/data" element={<DataPage />} />
          </Routes>
    </Fragment>
  </Router>
  );
}

export default App;