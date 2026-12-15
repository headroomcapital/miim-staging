const objects = [
  {
    id: 'miim-i',
    number: '001',
    name: 'MIIM-I',
    series: 'I-Series',
    year: 2027,
    dimensions: '2100 × 1000 × 760 mm',
    dimensionDetails: [
      { label: 'Length', value: '2100 mm' },
      { label: 'Width', value: '1000 mm' },
      { label: 'Height', value: '760 mm' },
      { label: 'Tabletop thickness', value: '38 mm' },
      { label: 'Corner radius', value: '55 mm' },
      { label: 'Column diameter', value: 'Ø 400 mm' },
      { label: 'Column spacing (centre to centre)', value: '1050 mm' },
    ],
    weight: '68 kg',
    materials: 'Lacquered MDF top, rolled hollow columns',
    baseMaterials: 'Brushed Aluminium · Brushed Brass',
    status: 'In production',
    edition: 'Open',
    note: 'The first object in the I-Series.\nIt establishes the structural relationship that defines the collection.',
    description: 'MIIM-I introduces the spatial grammar of the series: a horizontal surface resting on two vertical columns. The proportions were determined through a balance of calculation and intuition, reflecting the studio\'s approach to irrational minimalism.',
    seriesNote: 'The I-Series is defined by a simple structural relationship: a horizontal surface resting on vertical columns. Dimensions, materials and colour expressions vary across iterations, while the structural logic remains constant. Through these variations, the series explores how proportion shapes spatial presence.',
    colors: [
      { name: 'Signal Yellow', hex: '#DFE145', key: 'yellow', code: 'Y', ral: '1016' },
      { name: 'Stone', hex: '#DAD1C3', key: 'stone', code: 'S', ral: '1015' },
      { name: 'Cobalt Blue', hex: '#25227B', key: 'cobalt', code: 'C', ral: '5002' },
      { name: 'Plum', hex: '#502D38', key: 'plum', code: 'P', ral: '4007' },
    ],
    images: {
      hero: '/images/miim-i-cobalt-aluminium-v3.jpg',
      yellow: '/images/miim-i-yellow-aluminium-v3.jpg',
      stone: '/images/miim-i-stone-aluminium-v3.jpg',
      cobalt: '/images/miim-i-cobalt-aluminium-v3.jpg',
      plum: '/images/miim-i-plum-aluminium-v3.jpg',
      yellow_brass: '/images/miim-i-yellow-brass-v3.jpg',
      stone_brass: '/images/miim-i-stone-brass-v3.jpg',
      cobalt_brass: '/images/miim-i-cobalt-brass-v3.jpg',
      plum_brass: '/images/miim-i-plum-brass-v3.jpg',
    },
    bases: [
      { key: 'aluminium', code: 'A', label: 'Aluminium' },
      { key: 'brass', code: 'B', label: 'Brushed Brass' },
    ],
    // Dec 2026: Jochem's Blender renders (colour images -v3, wide hero -v3-wide-v8, close-ups -v5). Older images kept
    heroWide: 'wide-v8',
    heroWidths: [1280, 1920, 2880, 3840, 4800, 6336],
    thumbnail: '/images/miim-i-yellow-aluminium-v3.jpg',
    // One in-situ photo per version, keyed by code (base A/B + colour Y/S/C/P). Missing codes fall back
    // to the same colour on the other base, then to inSitu. Dec 2026: AC, AP, BS still to be made (by reprompting)
    inSituByCode: {
      AY: { src: '/images/miim-i-yellow-aluminium-insitu-walnut-v5.jpg', caption: 'MIIM-I · Signal Yellow · Aluminium', credit: 'Chairs: Charlotte Perriand, Méribel · Lamp: Achille Castiglioni, Arco', alt: 'MIIM-I in signal yellow with aluminium base in a walnut-panelled room' },
      AS: { src: '/images/miim-i-stone-aluminium-insitu-canal-v5.jpg', caption: 'MIIM-I · Stone · Aluminium', credit: 'Chairs: Hans J. Wegner, CH24 · Lamp: Poul Henningsen, PH5', alt: 'MIIM-I in stone with aluminium base in an Amsterdam canal house' },
      BY: { src: '/images/miim-i-yellow-brass-insitu-birch-mvs-v5.jpg', caption: 'MIIM-I · Signal Yellow · Brushed Brass', credit: 'Chairs: Muller Van Severen, Alu Chair · Lamp: Alvar Aalto, Golden Bell', alt: 'MIIM-I in signal yellow with brass base and aluminium chairs before a birch forest' },
      BC: { src: '/images/miim-i-cobalt-brass-insitu-farmhouse-v5.jpg', caption: 'MIIM-I · Cobalt Blue · Brushed Brass', credit: 'Chairs: Pierre Jeanneret, Office Cane · Lamp: Isamu Noguchi, Akari', alt: 'MIIM-I in cobalt with brass base in a brick-and-limewash farmhouse with a limestone floor' },
      BP: { src: '/images/miim-i-plum-brass-insitu-terracotta-v5.jpg', caption: 'MIIM-I · Plum · Brushed Brass', credit: 'Chairs: Pierre Jeanneret, Chandigarh · Lamp: Isamu Noguchi, Akari', alt: 'MIIM-I in plum with brass base in a whitewashed room with terracotta floor' },
    },
    inSitu: {
      src: '/images/miim-i-plum-brass-insitu-terracotta-v5.jpg',
      alt: 'MIIM-I in plum with brass base in a whitewashed room with terracotta floor',
      caption: 'MIIM-I · Plum · Brushed Brass',
      credit: 'Chairs: Pierre Jeanneret, Chandigarh · Lamp: Isamu Noguchi, Akari',
    },
    details: {
      views: [
        { key: 'frontal', label: 'Frontal' },
        { key: 'angle', label: 'Angled' },
      ],
      // -v4 = 4K close-ups in the new materiality (Nov 2026); older close-ups kept in public/images
      src: (color, base, view) => `/images/miim-i-${color}-${base}-detail-${view}-v5.jpg`,
      widths: [640, 1280, 1920, 2880, 3840],
    },
  },
  {
    id: 'miim-ii',
    number: '002',
    name: 'MIIM-II',
    series: 'I-Series',
    year: 2027,
    dimensions: '1000 × 1000 × 760 mm',
    dimensionDetails: [
      { label: 'Length', value: '1000 mm' },
      { label: 'Width', value: '1000 mm' },
      { label: 'Height', value: '760 mm' },
      { label: 'Tabletop thickness', value: '38 mm' },
    ],
    materials: 'Lacquered MDF top, rolled hollow column',
    baseMaterials: 'Brushed Aluminium · Brushed Brass',
    status: 'In production',
    edition: 'Open',
    note: 'The second object in the I-Series.\nThe structural relationship reduced to a single column.',
    description: 'MIIM-II carries the grammar of the series to its most concentrated form: a square surface resting on one vertical column. With the second support removed, the surface appears to hover, held in place by proportion alone.',
    seriesNote: 'The I-Series is defined by a simple structural relationship: a horizontal surface resting on vertical columns. Dimensions, materials and colour expressions vary across iterations, while the structural logic remains constant. Through these variations, the series explores how proportion shapes spatial presence.',
    colors: [
      { name: 'Signal Yellow', hex: '#DFE145', key: 'yellow', code: 'Y', ral: '1016' },
      { name: 'Stone', hex: '#DAD1C3', key: 'stone', code: 'S', ral: '1015' },
      { name: 'Cobalt Blue', hex: '#25227B', key: 'cobalt', code: 'C', ral: '5002' },
      { name: 'Plum', hex: '#502D38', key: 'plum', code: 'P', ral: '4007' },
    ],
    bases: [
      { key: 'aluminium', code: 'A', label: 'Aluminium' },
      { key: 'brass', code: 'B', label: 'Brushed Brass' },
    ],
    images: {
      hero: '/images/miim-ii-stone-aluminium-v4.jpg',
      yellow: '/images/miim-ii-yellow-aluminium-v4.jpg',
      stone: '/images/miim-ii-stone-aluminium-v4.jpg',
      cobalt: '/images/miim-ii-cobalt-aluminium-v4.jpg',
      plum: '/images/miim-ii-plum-aluminium-v4.jpg',
      yellow_brass: '/images/miim-ii-yellow-brass-v4.jpg',
      stone_brass: '/images/miim-ii-stone-brass-v4.jpg',
      cobalt_brass: '/images/miim-ii-cobalt-brass-v4.jpg',
      plum_brass: '/images/miim-ii-plum-brass-v4.jpg',
    },
    // Dec 2026: Jochem's Blender renders (colour images -v4, wide hero -v4-wide-v8 at its source width 5259, close-ups -v5). Older images kept
    heroWide: 'wide-v8',
    heroWidths: [1280, 1920, 2880, 3840, 4800, 5259],
    thumbnail: '/images/miim-ii-stone-aluminium-v4.jpg',
    // See MIIM-I. Dec 2026: AY, AS, AP, BS, BC still to be made (by reprompting)
    inSituByCode: {
      BY: { src: '/images/miim-ii-yellow-brass-insitu-cafe-v5.jpg', caption: 'MIIM-II · Signal Yellow · Brushed Brass', credit: 'Chairs: Børge Mogensen, J39 · Lamp: Poul Henningsen, PH 3/2', alt: 'MIIM-II in signal yellow with brass base in a bright Scandinavian café corner' },
      AC: { src: '/images/miim-ii-cobalt-aluminium-insitu-birch-v5.jpg', caption: 'MIIM-II · Cobalt Blue · Aluminium', credit: 'Chairs: Alvar Aalto, Chair 66 · Lamp: Alvar Aalto, Golden Bell', alt: 'MIIM-II in cobalt with aluminium base in a bright birch-and-oak room' },
      BP: { src: '/images/miim-ii-plum-brass-insitu-terrazzo-v5.jpg', caption: 'MIIM-II · Plum · Brushed Brass', credit: 'Chairs: Muller Van Severen, Alu Chair · Lamp: Achille Castiglioni, Arco', alt: 'MIIM-II in plum with brass base on a terrazzo floor with powder-blue aluminium chairs' },
    },
    inSitu: {
      src: '/images/miim-ii-plum-brass-insitu-terrazzo-v5.jpg',
      alt: 'MIIM-II in plum with brass base on a terrazzo floor with powder-blue aluminium chairs',
      caption: 'MIIM-II · Plum · Brushed Brass',
      credit: 'Chairs: Muller Van Severen, Alu Chair · Lamp: Achille Castiglioni, Arco',
    },
    details: {
      views: [
        { key: 'frontal', label: 'Frontal' },
        { key: 'angle', label: 'Angled' },
      ],
      src: (color, base, view) => `/images/miim-ii-${color}-${base}-detail-${view}-v5.jpg`,
      widths: [640, 1280, 1920, 2880, 3840],
    },
  },
]

export default objects
