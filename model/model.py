import networkx as nx

from database.DAO import DAO


class Model:
    def __init__(self):
        self._lista_geni = []
        self._dizionario_geni = {}
        self._grafo = None
        self.best_cammino = []
        self.best_costo = 0


    # Legge i geni dal database, solo la prima volta
    def _leggi_geni(self):
        if len(self._lista_geni) == 0:
            self._lista_geni = DAO.read_all_genes()
            for g in self._lista_geni:  # Dalla lista costruisco anche il dizionario
                self._dizionario_geni[g.id_gene] = g


    # ESERCIZIO 1, GIÀ IMPLEMENTATO: costruzione del grafo.
    # Legge tutte le righe di interazione dal database ed elimina in Python
    # gli autoanelli e le coppie già inserite nell'altro verso
    def createGraph(self):
        self._leggi_geni()

        if self._grafo is not None:
            return self._grafo

        grafo = nx.Graph()
        grafo.add_nodes_from(self._lista_geni)

        for row in DAO.read_all_raw_interactions():
            gene1 = self._dizionario_geni[row["id_gene1"]]
            gene2 = self._dizionario_geni[row["id_gene2"]]
            if gene1 == gene2:  # Un gene che interagisce con se stesso: non è un arco
                continue
            if not grafo.has_edge(gene1, gene2):  # Se la coppia c'è già (nell'altro verso) non la inserisco di nuovo
                grafo.add_edge(gene1, gene2, correlazione=float(row["correlazione"]))

        self._grafo = grafo
        return self._grafo


    def ricerca_cammino(self, gene_sorgente, soglia):
        """
        ESERCIZIO 2: ricerca ricorsiva del cammino di costo massimo.
        :param gene_sorgente: il gene da cui partire
        :param soglia: soglia minima (esclusa) del peso degli archi
        :return: una tupla (cammino, costo), dove cammino è una lista di Gene.
                 Se non si può percorrere alcun arco, ([gene_sorgente], 0).
        """
        # TODO
        self.best_cammino = []
        self.best_costo = 0
        geni_visitati = set([gene_sorgente])
        self.ricorsione(gene_sorgente, soglia, geni_visitati, [gene_sorgente], 0)
        if self.best_cammino == []:
            return ([gene_sorgente], 0)

        else:
            return (self.best_cammino, self.best_costo)


    def ricorsione(self, gene_sorgente, soglia, visitati, sequenza_parziale, costo):
        if costo > self.best_costo:
            self.best_costo = costo
            self.best_cammino = list(sequenza_parziale)
        for nodo in self._grafo.neighbors(gene_sorgente):
            if nodo not in visitati and float(self._grafo[gene_sorgente][nodo]['correlazione'] >= soglia):
                sequenza_parziale.append(nodo)
                visitati.add(nodo)
                self.ricorsione(nodo, soglia, visitati, sequenza_parziale, costo + float(self._grafo[gene_sorgente][nodo]['correlazione']))
                visitati.remove(nodo)
                sequenza_parziale.pop()


