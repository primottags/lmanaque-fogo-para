import csv,unicodedata,collections
# Decreto Estadual PA 1.066/2008, Anexo Único na redação do Decreto 2.146/2022
RI={
'Guajará':"Belém,Ananindeua,Benevides,Marituba,Santa Bárbara do Pará",
'Guamá':"Castanhal,Colares,Curuçá,Igarapé-Açu,Inhangapi,Magalhães Barata,Maracanã,Marapanim,Santa Izabel do Pará,Santa Maria do Pará,Santo Antônio do Tauá,São Caetano de Odivelas,São Domingos do Capim,São Francisco do Pará,São João da Ponta,São Miguel do Guamá,Terra Alta,Vigia",
'Rio Caeté':"Augusto Corrêa,Bonito,Bragança,Cachoeira do Piriá,Capanema,Nova Timboteua,Peixe-Boi,Primavera,Quatipuru,Salinópolis,Santa Luzia do Pará,Santarém Novo,São João de Pirabas,Tracuateua,Viseu",
'Araguaia':"Água Azul do Norte,Bannach,Conceição do Araguaia,Cumaru do Norte,Floresta do Araguaia,Ourilândia do Norte,Pau D'Arco,Redenção,Rio Maria,Santa Maria das Barreiras,Santana do Araguaia,São Félix do Xingu,Sapucaia,Tucumã,Xinguara",
'Carajás':"Bom Jesus do Tocantins,Brejo Grande do Araguaia,Canaã dos Carajás,Curionópolis,Eldorado do Carajás,Marabá,Palestina do Pará,Parauapebas,Piçarra,São Domingos do Araguaia,São Geraldo do Araguaia,São João do Araguaia",
'Tocantins':"Abaetetuba,Acará,Baião,Barcarena,Cametá,Igarapé-Miri,Limoeiro do Ajuru,Mocajuba,Moju,Tailândia",
'Baixo Amazonas':"Alenquer,Almeirim,Belterra,Curuá,Faro,Juruti,Mojuí dos Campos,Monte Alegre,Óbidos,Oriximiná,Prainha,Santarém,Terra Santa",
'Lago de Tucuruí':"Breu Branco,Goianésia do Pará,Itupiranga,Jacundá,Nova Ipixuna,Novo Repartimento,Tucuruí",
'Rio Capim':"Abel Figueiredo,Aurora do Pará,Bujaru,Capitão Poço,Concórdia do Pará,Dom Eliseu,Garrafão do Norte,Ipixuna do Pará,Irituia,Mãe do Rio,Nova Esperança do Piriá,Ourém,Paragominas,Rondon do Pará,Tomé-Açu,Ulianópolis",
'Xingu':"Altamira,Anapu,Brasil Novo,Medicilândia,Pacajá,Placas,Porto de Moz,Senador José Porfírio,Uruará,Vitória do Xingu",
'Marajó':"Afuá,Anajás,Bagre,Breves,Cachoeira do Arari,Chaves,Curralinho,Gurupá,Melgaço,Muaná,Oeiras do Pará,Ponta de Pedras,Portel,Salvaterra,Santa Cruz do Arari,São Sebastião da Boa Vista,Soure",
'Tapajós':"Aveiro,Itaituba,Jacareacanga,Novo Progresso,Rurópolis,Trairão",
}
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace("'","").replace(' ','').replace('-','')
m2r={}
for r,s in RI.items():
    for n in s.split(','):
        assert norm(n) not in m2r, n; m2r[norm(n)]=r
print('lista do decreto:',len(m2r))
D='../dados/'
rows=list(csv.DictReader(open(D+'monitor_fogo_municipios_PA_mensal.csv')))
munis={(r['cod_ibge'],r['municipio']) for r in rows}
miss=[n for c,n in munis if norm(n) not in m2r]; print('municipios API',len(munis),'sem região:',miss)
print(collections.Counter(m2r[norm(n)] for c,n in munis))
with open(D+'municipios_regiao_integracao_PA.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['cod_ibge','municipio','regiao_integracao'])
    for c,n in sorted(munis,key=lambda x:x[1]): w.writerow([c,n,m2r[norm(n)]])
