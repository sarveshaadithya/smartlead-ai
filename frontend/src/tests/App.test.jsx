import React from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import Login from '../pages/Login';
import LeadScoreBadge from '../components/leads/LeadScoreBadge';
import Dashboard from '../pages/Dashboard';
import { AuthContext } from '../context/AuthContext';
import { leadService } from '../services/leadService';

describe('SmartLead AI Frontend Components', () => {
  it('renders LeadScoreBadge with score and category label', () => {
    render(
      <div>
        <LeadScoreBadge score={88} category="High Potential" />
        <LeadScoreBadge score={64} category="Medium Potential" />
        <LeadScoreBadge score={25} category="Low Potential" />
      </div>
    );
    expect(screen.getByText('88/100')).toBeInTheDocument();
    expect(screen.getByText('High Potential')).toBeInTheDocument();
    expect(screen.getByText('Medium Potential')).toBeInTheDocument();
    expect(screen.getByText('Low Potential')).toBeInTheDocument();
  });

  it('renders Login page and fills fictional demo credentials', () => {
    render(
      <MemoryRouter>
        <AuthContext.Provider value={{ login: vi.fn(), isAuthenticated: false }}>
          <Login />
        </AuthContext.Provider>
      </MemoryRouter>
    );
    expect(screen.getByText(/SmartLead AI/i)).toBeInTheDocument();
    fireEvent.click(screen.getByText('Demo Sales Rep'));
    const emailInput = screen.getByDisplayValue('sales@smartlead.demo');
    expect(emailInput).toBeInTheDocument();
  });

  it('shows dataset upload screen and clear instructions when Leads.csv is missing', async () => {
    vi.spyOn(leadService, 'getDatasetStatus').mockResolvedValue({
      dataset_present: false,
      dataset_path: 'ml_engine/data/raw/Leads.csv',
      db_lead_count: 0,
      model_ready: false,
      expected_rows: 9240,
      expected_columns: 37,
      instructions: 'Upload the official X Education Lead Scoring CSV (Leads.csv: 9,240 records and 37 columns).',
    });

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/X Education Dataset Required/i)).toBeInTheDocument();
    });
    expect(screen.getAllByText(/9,240 records and 37 columns/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Click to upload Leads\.csv/i)).toBeInTheDocument();
  });
});
