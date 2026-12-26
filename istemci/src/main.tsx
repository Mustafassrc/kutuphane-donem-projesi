import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router';
import { App } from './App';
import { BildirimSaglayici } from './baglam/BildirimBaglami';
import { OturumSaglayici } from './baglam/OturumBaglami';
import './stil.css';

createRoot(document.getElementById('kok')!).render(
  <StrictMode>
    <BrowserRouter>
      <OturumSaglayici>
        <BildirimSaglayici>
          <App />
        </BildirimSaglayici>
      </OturumSaglayici>
    </BrowserRouter>
  </StrictMode>,
);
