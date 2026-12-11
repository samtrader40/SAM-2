-- SAM-2 migration 0002: seed initial controlled taxonomy v1.0
-- Labels and definitions are sourced from docs/TAXONOMY_AND_CLASSIFICATION.md.
BEGIN;

INSERT INTO taxonomy_versions(version_label,status,effective_at,change_note)
VALUES ('1.0','active',now(),'Initial approved SAM-2 taxonomy baseline');

-- Primary item types
INSERT INTO taxonomy_nodes(taxonomy_version_id,stable_key,legacy_code,node_type,display_name,definition,sort_order)
SELECT v.id,x.key,x.code,'item_type',x.label,x.definition,x.ord
FROM taxonomy_versions v
CROSS JOIN (VALUES
 ('opportunity','IT-01','Opportunity','An application-based or participation-based opportunity offering funding, education, professional development, research participation, or recognition.',1),
 ('research','IT-02','Research','A research activity, project, study, or scientific investigation.',2),
 ('publication','IT-03','Publication','A published scientific, academic, technical, or institutional work.',3),
 ('conference','IT-04','Conference','An organized academic or professional conference, symposium, congress, or comparable scholarly gathering.',4),
 ('event','IT-05','Event','A scheduled activity, workshop, webinar, seminar, training session, or other organized event that is not primarily classified as a conference.',5),
 ('announcement','IT-06','Announcement','An official notice or communication providing information about an institutional activity, decision, opening, update, or change.',6),
 ('initiative','IT-07','Initiative','An organized program, campaign, project, or action intended to achieve a defined objective.',7),
 ('policy','IT-08','Policy','A formal policy, regulation, resolution, strategy, framework, or institutional decision.',8),
 ('report','IT-09','Report','A structured document presenting findings, assessments, statistics, monitoring results, or institutional analysis.',9),
 ('news_development','IT-10','News Development','A significant recent development or verified update relevant to SAM-2 coverage areas.',10)
) AS x(key,code,label,definition,ord)
WHERE v.version_label='1.0';

-- Opportunity subtypes, parented to opportunity
INSERT INTO taxonomy_nodes(taxonomy_version_id,stable_key,legacy_code,node_type,display_name,definition,parent_node_id,sort_order)
SELECT v.id,x.key,x.code,'opportunity_subtype',x.label,x.definition,p.id,x.ord
FROM taxonomy_versions v
CROSS JOIN (VALUES
 ('scholarship','OS-01','Scholarship','Financial support for academic study or degree programs.',1),
 ('grant','OS-02','Grant','Financial support for research, projects, initiatives, or other eligible activities.',2),
 ('fellowship','OS-03','Fellowship','A structured professional, academic, or research development opportunity.',3),
 ('research_position','OS-04','Research Position','An opportunity to participate in or undertake research within an institution or project.',4),
 ('internship','OS-05','Internship','Practical work experience or structured professional training within an organization.',5),
 ('training','OS-06','Training','A structured learning or skills-development opportunity.',6),
 ('award','OS-07','Award','Recognition or a prize awarded for achievement, contribution, or excellence.',7),
 ('call_for_papers','OS-08','Call for Papers','An invitation to submit academic or scientific contributions for publication or presentation.',8),
 ('funding_call','OS-09','Funding Call','A formal invitation to apply for financial support under a defined funding program.',9),
 ('professional_program','OS-10','Professional Program','A structured professional development, leadership, exchange, or capacity-building program.',10)
) AS x(key,code,label,definition,ord)
JOIN taxonomy_nodes p ON p.taxonomy_version_id=v.id AND p.stable_key='opportunity' AND p.node_type='item_type'
WHERE v.version_label='1.0';

-- Primary topic domains
INSERT INTO taxonomy_nodes(taxonomy_version_id,stable_key,legacy_code,node_type,display_name,definition,sort_order)
SELECT v.id,x.key,x.code,'topic_domain',x.label,x.definition,x.ord
FROM taxonomy_versions v
CROSS JOIN (VALUES
 ('climate','TD-01','Climate','Climate systems, climate science, climate variability, climate impacts, and climate-related research.',1),
 ('mitigation','TD-02','Mitigation','Actions, technologies, policies, and research intended to reduce greenhouse gas emissions or address their causes.',2),
 ('adaptation','TD-03','Adaptation','Strategies, measures, research, and solutions intended to reduce vulnerability and strengthen resilience to environmental and climate impacts.',3),
 ('sustainability','TD-04','Sustainability','Sustainable development, resource management, sustainable practices, and integrated environmental, social, and economic approaches.',4),
 ('biodiversity','TD-05','Biodiversity','Biological diversity, species, genetic diversity, ecological interactions, and biodiversity assessment.',5),
 ('ecosystems','TD-06','Ecosystems','Ecosystem structure, function, processes, restoration, ecosystem services, and ecological systems.',6),
 ('conservation','TD-07','Conservation','Protection, management, restoration, and sustainable use of species, habitats, and natural resources.',7),
 ('pollution','TD-08','Pollution','Environmental contamination, pollutants, exposure, monitoring, prevention, and remediation.',8),
 ('waste','TD-09','Waste','Waste management, recycling, circular economy, waste reduction, and treatment technologies.',9),
 ('environmental_health','TD-10','Environmental Health','Relationships between environmental conditions and human health, including environmental exposure and associated health risks.',10),
 ('one_health','TD-11','One Health','Integrated approaches connecting human, animal, plant, and environmental health.',11),
 ('environmental_microbiology','TD-12','Environmental Microbiology','Microorganisms and microbial processes in environmental systems, including microbial ecology, environmental monitoring, and bioremediation.',12),
 ('water','TD-13','Water','Water resources, water quality, aquatic systems, water security, treatment, and management.',13),
 ('energy','TD-14','Energy','Energy systems, renewable energy, energy efficiency, and environmental aspects of energy production and use.',14),
 ('food_systems','TD-15','Food Systems','Food production, food security, food sustainability, food safety, and the environmental dimensions of food systems.',15),
 ('governance','TD-16','Governance','Environmental governance, institutional frameworks, environmental law, policy implementation, and decision-making.',16),
 ('education_and_capacity_building','TD-17','Education and Capacity Building','Environmental education, scientific learning, institutional capacity development, and professional skills development.',17),
 ('environmental_science_and_innovation','TD-18','Environmental Science and Innovation','Interdisciplinary environmental science, scientific innovation, emerging environmental technologies, applied environmental research, and cross-cutting environmental solutions.',18)
) AS x(key,code,label,definition,ord)
WHERE v.version_label='1.0';

-- Initial subtopics. Each row is attached to its governed parent domain.
INSERT INTO taxonomy_nodes(taxonomy_version_id,stable_key,legacy_code,node_type,display_name,definition,parent_node_id,sort_order)
SELECT v.id,x.key,x.code,'subtopic',x.label,x.definition,p.id,x.ord
FROM taxonomy_versions v
CROSS JOIN (VALUES
 ('marine_ecosystems','ST-MAR-01','Marine Ecosystems','Marine and ocean ecosystem structure and processes.','ecosystems',1),
 ('coastal_ecosystems','ST-MAR-02','Coastal Ecosystems','Coastal ecosystem structure and processes.','ecosystems',2),
 ('marine_biodiversity','ST-MAR-03','Marine Biodiversity','Biological diversity in marine environments.','biodiversity',3),
 ('marine_conservation','ST-MAR-04','Marine Conservation','Protection and management of marine species and habitats.','conservation',4),
 ('coastal_conservation','ST-MAR-05','Coastal Conservation','Protection and management of coastal habitats.','conservation',5),
 ('coral_reefs','ST-MAR-06','Coral Reefs','Coral reef ecology, monitoring, restoration, and protection.','ecosystems',6),
 ('marine_protected_areas','ST-MAR-07','Marine Protected Areas','Protected area designation and management in marine environments.','conservation',7),
 ('ocean_pollution','ST-MAR-08','Ocean Pollution','Pollution affecting ocean and marine environments.','pollution',8),
 ('marine_plastic_pollution','ST-MAR-09','Marine Plastic Pollution','Plastic waste and microplastics in marine environments.','pollution',9),
 ('coastal_restoration','ST-MAR-10','Coastal Restoration','Restoration of coastal habitats and ecological functions.','conservation',10),
 ('ocean_coastal_monitoring','ST-MAR-11','Ocean and Coastal Monitoring','Monitoring systems and assessment of ocean and coastal environments.','ecosystems',11),
 ('marine_coastal_resource_management','ST-MAR-12','Marine and Coastal Resource Management','Sustainable management of marine and coastal resources.','conservation',12),
 ('sustainable_agriculture','ST-AGR-01','Sustainable Agriculture','Agricultural practices that support long-term environmental and resource sustainability.','food_systems',13),
 ('agroecology','ST-AGR-02','Agroecology','Ecological principles and practices applied to agricultural systems.','food_systems',14),
 ('agricultural_biodiversity','ST-AGR-03','Agricultural Biodiversity','Diversity of crops, livestock, and associated organisms in agricultural systems.','biodiversity',15),
 ('soil_health','ST-AGR-04','Soil Health','Soil condition, function, fertility, and biological health.','ecosystems',16),
 ('soil_conservation','ST-AGR-05','Soil Conservation','Protection of soil from erosion, degradation, and loss.','conservation',17),
 ('land_degradation','ST-AGR-06','Land Degradation','Processes and impacts of land and soil degradation.','ecosystems',18),
 ('land_restoration','ST-AGR-07','Land Restoration','Restoration of degraded land and associated ecological functions.','conservation',19),
 ('sustainable_land_management','ST-AGR-08','Sustainable Land Management','Integrated management practices for sustainable land use.','ecosystems',20),
 ('climate_smart_agriculture','ST-AGR-09','Climate-Smart Agriculture','Agricultural approaches addressing climate adaptation and mitigation.','food_systems',21),
 ('sustainable_food_production','ST-AGR-10','Sustainable Food Production','Environmentally sustainable food production methods and systems.','food_systems',22),
 ('agricultural_water_management','ST-AGR-11','Agricultural Water Management','Water use, efficiency, and management in agriculture.','water',23),
 ('land_use_change','ST-AGR-12','Land Use and Land-Use Change','Patterns and impacts of land use and land-use change.','ecosystems',24),
 ('bioremediation','ST-BIO-01','Bioremediation','Use of biological systems to remove or reduce environmental contaminants.','environmental_microbiology',25),
 ('microbial_bioremediation','ST-BIO-02','Microbial Bioremediation','Use of microorganisms to remediate contaminated environments.','environmental_microbiology',26),
 ('environmental_biotechnology_applications','ST-BIO-03','Environmental Biotechnology Applications','Biotechnology applications addressing environmental challenges.','environmental_science_and_innovation',27),
 ('industrial_biotechnology_environmental','ST-BIO-04','Industrial Biotechnology for Environmental Applications','Industrial biotechnology processes with environmental applications.','environmental_science_and_innovation',28),
 ('microbial_biotechnology','ST-BIO-05','Microbial Biotechnology','Use and engineering of microorganisms for useful products or processes.','environmental_microbiology',29),
 ('wastewater_biotechnology','ST-BIO-06','Wastewater Biotechnology','Biological and biotechnological processes for wastewater treatment.','water',30),
 ('environmental_biosensors','ST-BIO-07','Biosensors for Environmental Monitoring','Biological sensing technologies for environmental monitoring.','environmental_science_and_innovation',31),
 ('biological_waste_treatment','ST-BIO-08','Biological Waste Treatment','Biological treatment and processing of waste.','waste',32),
 ('bio_based_environmental_solutions','ST-BIO-09','Bio-based Environmental Solutions','Bio-based technologies and solutions for environmental applications.','environmental_science_and_innovation',33),
 ('microbial_resource_recovery','ST-BIO-10','Microbial Resource Recovery','Microbial processes for recovery of resources from waste streams.','environmental_microbiology',34),
 ('environmental_molecular_biotechnology','ST-BIO-11','Environmental Molecular Biotechnology','Molecular biotechnology approaches applied to environmental systems.','environmental_microbiology',35),
 ('biodegradation_biotransformation','ST-BIO-12','Biodegradation and Biotransformation','Biological breakdown and transformation of compounds in environmental systems.','environmental_microbiology',36)
) AS x(key,code,label,definition,parent_key,ord)
JOIN taxonomy_nodes p ON p.taxonomy_version_id=v.id AND p.stable_key=x.parent_key AND p.node_type='topic_domain'
WHERE v.version_label='1.0';

-- Fail the migration if the seeded baseline is incomplete.
DO $$
DECLARE
  item_types integer;
  subtypes integer;
  domains integer;
  subtopics integer;
BEGIN
  SELECT count(*) INTO item_types FROM taxonomy_nodes n JOIN taxonomy_versions v ON v.id=n.taxonomy_version_id WHERE v.version_label='1.0' AND n.node_type='item_type';
  SELECT count(*) INTO subtypes FROM taxonomy_nodes n JOIN taxonomy_versions v ON v.id=n.taxonomy_version_id WHERE v.version_label='1.0' AND n.node_type='opportunity_subtype';
  SELECT count(*) INTO domains FROM taxonomy_nodes n JOIN taxonomy_versions v ON v.id=n.taxonomy_version_id WHERE v.version_label='1.0' AND n.node_type='topic_domain';
  SELECT count(*) INTO subtopics FROM taxonomy_nodes n JOIN taxonomy_versions v ON v.id=n.taxonomy_version_id WHERE v.version_label='1.0' AND n.node_type='subtopic';
  IF item_types <> 10 OR subtypes <> 10 OR domains <> 18 OR subtopics <> 36 THEN
    RAISE EXCEPTION 'Taxonomy seed count mismatch: item_types %, subtypes %, domains %, subtopics %', item_types, subtypes, domains, subtopics;
  END IF;
END $$;

COMMIT;
