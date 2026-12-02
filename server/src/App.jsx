import React, { useState, useEffect } from 'react';
import {
  Content,
  Theme,
  Grid,
  Column,
  Dropdown,
  ComboBox,
  Button,
  Tile,
  StructuredListWrapper,
  StructuredListHead,
  StructuredListBody,
  StructuredListRow,
  StructuredListCell,
  Tag,
  Loading
} from '@carbon/react';
import { Renew, Add, TrashCan } from '@carbon/icons-react';
import axios from 'axios';
import './App.scss';

const API_BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');
if (API_BASE_URL) {
  axios.defaults.baseURL = API_BASE_URL;
}

const resolveSpriteUrl = (spritePath) => {
  if (!spritePath || !spritePath.startsWith('/sprites/')) {
    return spritePath;
  }
  return `${import.meta.env.BASE_URL}${spritePath.slice(1)}`;
};

function App() {
  const [starters] = useState([
    { id: '255', text: 'Torchic', pokedex_id: '255' },
    { id: '252', text: 'Treecko', pokedex_id: '252' },
    { id: '258', text: 'Mudkip', pokedex_id: '258' }
  ]);
  
  const [encounters, setEncounters] = useState([]);
  const [selectedStarter, setSelectedStarter] = useState(null);
  const [selectedEncounter, setSelectedEncounter] = useState(null);
  const [encounterPokemon, setEncounterPokemon] = useState([]);
  const [generatedTeam, setGeneratedTeam] = useState(null);
  const [selectedTeamOption, setSelectedTeamOption] = useState(null);
  const [loading, setLoading] = useState(false);
  
  // Custom team builder state
  const [allPokemon, setAllPokemon] = useState([]);
  const [customTeam, setCustomTeam] = useState([]);
  const [selectedPokemonToAdd, setSelectedPokemonToAdd] = useState(null);
  const [isCustomTeam, setIsCustomTeam] = useState(false);

  useEffect(() => {
    // Fetch encounters from backend
    axios.get('/api/encounters')
      .then(response => {
        const encounterOptions = response.data.map((enc, idx) => ({
          id: enc,
          text: enc
        }));
        setEncounters(encounterOptions);
      })
      .catch(error => {
        console.error('Error fetching encounters:', error);
      });
    
    // Fetch all Pokemon for custom team builder
    axios.get('/api/pokemon')
      .then(response => {
        setAllPokemon(response.data);
      })
      .catch(error => {
        console.error('Error fetching Pokemon:', error);
      });
  }, []);

  useEffect(() => {
    if (selectedEncounter) {
      // Check if custom team is selected
      if (selectedEncounter.text === 'Custom Team') {
        setIsCustomTeam(true);
        setEncounterPokemon([]);
        return;
      }
      
      setIsCustomTeam(false);
      
      // Fetch pokemon for selected encounter, passing starter if it's a rival battle
      const params = selectedEncounter.text.includes('May/Brendan') && selectedStarter
        ? `?starter=${selectedStarter.text}`
        : '';
      
      axios.get(`/api/encounter/${encodeURIComponent(selectedEncounter.text)}${params}`)
        .then(response => {
          setEncounterPokemon(response.data.pokemon);
          // Add trainer info to selectedEncounter
          setSelectedEncounter({
            ...selectedEncounter,
            trainerImage: response.data.trainerImage,
            trainerName: response.data.trainerName,
            badge: response.data.badge,
            specialty: response.data.specialty
          });
        })
        .catch(error => {
          console.error('Error fetching encounter pokemon:', error);
        });
    }
  }, [selectedEncounter?.text, selectedStarter?.text]);

  // Helper function to add local sprite to Pokemon
  const addPokemonSprite = (pokemon) => {
    return {
      ...pokemon,
      image: resolveSpriteUrl(`/sprites/pokemons/${pokemon.name.toLowerCase()}.png`)
    };
  };

  const handleAddPokemon = () => {
    if (!selectedPokemonToAdd) {
      alert('Please select a Pokemon to add');
      return;
    }
    
    if (customTeam.length >= 6) {
      alert('Maximum 6 Pokemon allowed in custom team');
      return;
    }
    
    setCustomTeam([...customTeam, selectedPokemonToAdd]);
    setSelectedPokemonToAdd(null);
  };
  
  const handleRemovePokemon = (index) => {
    const newTeam = customTeam.filter((_, i) => i !== index);
    setCustomTeam(newTeam);
  };

  const handleGenerateTeam = async () => {
    if (!selectedStarter || !selectedEncounter) {
      alert('Please select both a starter and an encounter');
      return;
    }
    
    // Validate custom team
    if (isCustomTeam && customTeam.length === 0) {
      alert('Please add at least 1 Pokemon to your custom team');
      return;
    }

    setLoading(true);
    setGeneratedTeam(null); // Clear previous team
    setSelectedTeamOption(null); // Clear selected team option
    try {
      let payload = {
        starter: selectedStarter.pokedex_id
      };
      
      if (isCustomTeam) {
        // For custom team, send 'custom' as encounter and the Pokemon IDs
        payload.encounter = 'custom';
        payload.custom = customTeam.map(p => parseInt(p.pokedex_id));
      } else {
        // Parse encounter name to get simplified format
        let encounterName = selectedEncounter.text;
        let simplifiedEncounter;
        
        if (encounterName.includes('May/Brendan')) {
          // Map rival encounters to rival1, rival2, etc.
          const rivalMapping = {
            'May/Brendan - Route 103': 'rival1',
            'May/Brendan - Route 104': 'rival2',
            'May/Brendan - Route 110': 'rival3',
            'May/Brendan - Route 119': 'rival4',
            'May/Brendan - Lilycove City': 'rival5',
          };
          simplifiedEncounter = rivalMapping[encounterName] || 'rival1';
        } else {
          // Extract just the trainer name (before the dash)
          simplifiedEncounter = encounterName.split(' - ')[0];
        }
        
        payload.encounter = simplifiedEncounter;
      }
      
      const response = await axios.post('/api/generate-team', payload);
      
      // Add local sprites to all Pokemon in all teams
      const teamsWithSprites = response.data.teams.map(teamOption => ({
        ...teamOption,
        team: teamOption.team.map(addPokemonSprite)
      }));
      
      setGeneratedTeam({
        ...response.data,
        teams: teamsWithSprites
      });
      
      // Set the first team option as default
      if (response.data.teams && response.data.teams.length > 0) {
        setSelectedTeamOption({ id: 0, text: response.data.teams[0].name });
      }
    } catch (error) {
      console.error('Error generating team:', error);
      alert('Failed to generate team');
    } finally {
      setLoading(false);
    }
  };

  const getTypeColor = (type) => {
    // Use neutral colors for Carbon tags, actual colors will be applied via CSS
    const colors = {
      'Fire': 'red',
      'Water': 'blue',
      'Grass': 'green',
      'Electric': 'outline',     // Will style with CSS for yellow
      'Psychic': 'magenta',
      'Fighting': 'outline',     // Will style with CSS for orange
      'Normal': 'gray',
      'Flying': 'cyan',
      'Ground': 'warm-gray',
      'Rock': 'cool-gray',
      'Bug': 'teal',
      'Ghost': 'purple',
      'Steel': 'cool-gray',
      'Ice': 'cyan',
      'Dragon': 'purple',
      'Dark': 'high-contrast',
      'Poison': 'magenta'
    };
    return colors[type] || 'gray';
  };

  return (
    <Theme theme="g100">
      <Content className="app-content">
        <Grid className="app-grid">
          <Column lg={16} md={8} sm={4}>
            <h1 className="app-title">Pokemon Emerald Line Matching</h1>
          </Column>

          {/* Input Section */}
          <Column lg={4} md={4} sm={4}>
            <Tile className="input-tile">
              <h3 className="section-title">Select Your Options</h3>
              
              <div className="dropdown-container">
                <Dropdown
                  id="starter-dropdown"
                  titleText="Starter Pokemon"
                  label="Choose your starter"
                  items={starters}
                  itemToString={(item) => (item ? item.text : '')}
                  onChange={({ selectedItem }) => setSelectedStarter(selectedItem)}
                  disabled={loading}
                />
              </div>

              <div className="dropdown-container">
                <Dropdown
                  id="encounter-dropdown"
                  titleText="Opponent"
                  label="Choose your opponent"
                  items={encounters}
                  itemToString={(item) => (item ? item.text : '')}
                  onChange={({ selectedItem }) => setSelectedEncounter(selectedItem)}
                  disabled={!selectedStarter || loading}
                />
              </div>

              <Button
                className="generate-button"
                renderIcon={Renew}
                onClick={handleGenerateTeam}
                disabled={!selectedStarter || !selectedEncounter || loading || (isCustomTeam && customTeam.length === 0)}
              >
                {loading ? 'Generating...' : 'Generate Team'}
              </Button>
            </Tile>
          </Column>

          {/* Opponent Pokemon Section or Custom Team Builder */}
          <Column lg={12} md={8} sm={4}>
            <Tile className="opponent-tile">
              <h3 className="section-title">
                {isCustomTeam ? 'Build Your Custom Team' : "Opponent's Pokemon"}
              </h3>
              
              {/* Custom Team Builder */}
              {isCustomTeam ? (
                <div className="custom-team-builder">
                  <div className="custom-team-controls">
                    <ComboBox
                      id="pokemon-selector"
                      titleText="Select Pokemon to Add"
                      placeholder="Search and select Pokemon"
                      items={allPokemon}
                      itemToString={(item) => (item ? item.text : '')}
                      selectedItem={selectedPokemonToAdd}
                      onChange={({ selectedItem }) => setSelectedPokemonToAdd(selectedItem)}
                      disabled={customTeam.length >= 6 || loading}
                      shouldFilterItem={({ item, inputValue }) => {
                        if (!inputValue) return true;
                        return item.text.toLowerCase().includes(inputValue.toLowerCase());
                      }}
                    />
                    <Button
                      renderIcon={Add}
                      onClick={handleAddPokemon}
                      disabled={!selectedPokemonToAdd || customTeam.length >= 6 || loading}
                      className="add-pokemon-button"
                    >
                      Add Pokemon ({customTeam.length}/6)
                    </Button>
                  </div>
                  
                  {customTeam.length > 0 ? (
                    <div className="custom-team-list">
                      <h4 className="custom-team-subtitle">Your Custom Team:</h4>
                      <div className="custom-pokemon-grid">
                        {customTeam.map((pokemon, idx) => (
                          <div key={idx} className="custom-pokemon-card">
                            <img
                              src={resolveSpriteUrl(`/sprites/pokemons/${pokemon.name.toLowerCase()}.png`)}
                              alt={pokemon.name}
                              className="pokemon-sprite"
                              onError={(e) => {
                                e.target.src = `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokemon.pokedex_id}.png`;
                              }}
                            />
                            <div className="pokemon-number">#{pokemon.pokedex_id}</div>
                            <h5 className="pokemon-card-name">{pokemon.name}</h5>
                            {pokemon.type && (
                              <div className="pokemon-card-types">
                                {pokemon.type.map((type, typeIdx) => {
                                  const capitalizedType = type.charAt(0).toUpperCase() + type.slice(1);
                                  return (
                                    <Tag
                                      key={typeIdx}
                                      type={getTypeColor(capitalizedType)}
                                      size="sm"
                                      className={`type-${capitalizedType.toLowerCase()}`}
                                    >
                                      {capitalizedType}
                                    </Tag>
                                  );
                                })}
                              </div>
                            )}
                            <Button
                              kind="danger--ghost"
                              size="sm"
                              renderIcon={TrashCan}
                              onClick={() => handleRemovePokemon(idx)}
                              className="remove-pokemon-button"
                            >
                              Remove
                            </Button>
                          </div>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <p className="empty-state">Add Pokemon to your custom team (1-6 Pokemon)</p>
                  )}
                </div>
              ) : selectedEncounter && encounterPokemon.length > 0 ? (
                <div className="opponent-container">
                  {/* Trainer Info Section */}
                  <div className="trainer-info">
                    <img
                      src={resolveSpriteUrl(selectedEncounter.trainerImage)}
                      alt={selectedEncounter.trainerName}
                      className="trainer-image"
                    />
                    <h4 className="trainer-name">{selectedEncounter.trainerName}</h4>
                    <p className="trainer-badge">{selectedEncounter.badge}</p>
                    <p className="trainer-specialty">{selectedEncounter.specialty}</p>
                  </div>
                  
                  {/* Pokemon Grid */}
                  <div className="opponent-pokemon-grid">
                    {encounterPokemon.map((pokemon, idx) => (
                      <div key={idx} className="opponent-pokemon-card">
                        <img
                          src={resolveSpriteUrl(pokemon.image)}
                          alt={pokemon.name}
                          className="pokemon-sprite"
                        />
                        <div className="pokemon-number">#{pokemon.number}</div>
                        <h5 className="pokemon-card-name">{pokemon.name}</h5>
                        <p className="pokemon-card-level">Level {pokemon.level}</p>
                        <div className="pokemon-card-types">
                          {pokemon.type.map((type, typeIdx) => (
                            <Tag
                              key={typeIdx}
                              type={getTypeColor(type)}
                              size="sm"
                              className={`type-${type.toLowerCase()}`}
                            >
                              {type}
                            </Tag>
                          ))}
                        </div>
                        {pokemon.heldItem && (
                          <div className="pokemon-held-item">
                            <span className="held-label">Held:</span>
                            <img
                              src={resolveSpriteUrl(`/sprites/items/${pokemon.heldItem.toLowerCase().replace(/ /g, '-')}.png`)}
                              alt={pokemon.heldItem}
                              title={pokemon.heldItem}
                              className="item-sprite"
                            />
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <p className="empty-state">Select an encounter to view opponent's Pokemon</p>
              )}
            </Tile>
          </Column>

          {/* Generated Team Section */}
          {(generatedTeam || loading) && (
            <>
              <Column lg={16} md={8} sm={4}>
                <Tile className="team-tile">
                  <div className="team-header">
                    <h3 className="section-title">Your Generated Team</h3>
                    {generatedTeam && generatedTeam.teams && generatedTeam.teams.length > 0 && (
                      <Dropdown
                        id="team-option-dropdown"
                        titleText=""
                        label="Select team option"
                        items={generatedTeam.teams.map((team, idx) => ({ id: idx, text: team.name }))}
                        itemToString={(item) => (item ? item.text : '')}
                        selectedItem={selectedTeamOption}
                        onChange={({ selectedItem }) => setSelectedTeamOption(selectedItem)}
                        className="team-option-dropdown"
                        disabled={loading}
                      />
                    )}
                  </div>
                  {loading ? (
                    <div className="loading-container">
                      <Loading description="Generating team..." withOverlay={false} />
                    </div>
                  ) : generatedTeam ? (
                    <Grid className="team-grid">
                      {selectedTeamOption && generatedTeam.teams[selectedTeamOption.id].team.map((pokemon, idx) => (
                        <Column lg={5} md={4} sm={4} key={idx}>
                          <Tile className="pokemon-card">
                            {pokemon.image && (
                              <img
                                src={pokemon.image}
                                alt={pokemon.name}
                                className="team-pokemon-sprite"
                              />
                            )}
                            {pokemon.pokedex_id && (
                              <div className="team-pokemon-number">#{pokemon.pokedex_id}</div>
                            )}
                            <h4 className="pokemon-name">{pokemon.name}</h4>
                            <div className="pokemon-types">
                              {pokemon.type.map((type, typeIdx) => (
                                <Tag
                                  key={typeIdx}
                                  type={getTypeColor(type)}
                                  size="sm"
                                  className={`type-${type.toLowerCase()}`}
                                >
                                  {type}
                                </Tag>
                              ))}
                            </div>
                          </Tile>
                        </Column>
                      ))}
                    </Grid>
                  ) : null}
                </Tile>
              </Column>

              {/* Items, Berries, and Tips Section */}
              {generatedTeam && (
                <>
                  <Column lg={5} md={4} sm={4}>
                <Tile className="info-tile">
                  <h4 className="subsection-title">Recommended Items</h4>
                  <ul className="info-list">
                    {generatedTeam.items.map((item, idx) => (
                      <li key={idx}>{item}</li>
                    ))}
                  </ul>
                </Tile>
              </Column>

              <Column lg={5} md={4} sm={4}>
                <Tile className="info-tile">
                  <h4 className="subsection-title">Recommended Berries</h4>
                  <ul className="info-list">
                    {generatedTeam.berries.map((berry, idx) => (
                      <li key={idx}>{berry}</li>
                    ))}
                  </ul>
                </Tile>
              </Column>

              <Column lg={6} md={4} sm={4}>
                <Tile className="info-tile">
                  <h4 className="subsection-title">Battle Tips</h4>
                  <ul className="info-list">
                    {generatedTeam.tips.map((tip, idx) => (
                      <li key={idx}>{tip}</li>
                    ))}
                  </ul>
                </Tile>
                  </Column>
                </>
              )}
            </>
          )}
        </Grid>
      </Content>
    </Theme>
  );
}

export default App;
