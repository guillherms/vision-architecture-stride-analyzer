# 🤖 AI Threat Modeling for Cloud Architectures



Este projeto explora o uso de **Inteligência Artificial aplicada à modelagem de ameaças em arquiteturas de software**.

A proposta consiste em utilizar técnicas de **Computer Vision** para identificar automaticamente componentes presentes em **diagramas de arquitetura cloud**, como serviços **AWS e Azure**.

A partir dessa identificação, torna-se possível analisar os elementos da arquitetura e apoiar processos de **modelagem de ameaças utilizando o framework STRIDE**.

Dessa forma, o projeto investiga como modelos de visão computacional podem auxiliar na **interpretação automática de diagramas arquiteturais**, reduzindo o esforço manual e aumentando a escalabilidade da análise de segurança.

---

# 🧪 Metodologia

O desenvolvimento do projeto foi dividido em etapas, desde a criação do dataset até a análise de ameaças.

---

# 📊 1. Criação do Dataset

A primeira etapa consistiu na **criação do dataset de treinamento**.

Foram coletadas diversas imagens de **diagramas de arquitetura cloud disponíveis na internet**, contendo componentes de plataformas como **AWS e Azure**.

Após a coleta das imagens, foi utilizada a ferramenta **Label Studio** para realizar a **anotação manual dos componentes**.

Durante essa etapa:

- Cada componente da arquitetura foi identificado e marcado manualmente
- Foram definidas **labels específicas** para representar diferentes serviços
- As marcações foram feitas utilizando **bounding boxes**

Essa etapa foi essencial para a criação de um dataset estruturado para **treinamento de modelos de detecção de objetos**.

![Label Studio Annotation](docs/img/label-studio.png)


---

# 🧹 2. Tratamento e Preparação do Dataset

Após a criação inicial do dataset, foi realizada uma etapa de **tratamento e organização dos dados**.

Como o dataset contém arquiteturas **AWS e Azure**, foi necessário padronizar as labels utilizadas.

O dataset foi dividido em:

- **Train** → treinamento do modelo
- **Validation** → ajuste de hiperparâmetros
- **Test** → avaliação final do modelo

Essa divisão evita **overfitting** e melhora a capacidade de generalização.

---

# 🔄 3. Aumento do Dataset (Data Augmentation)

Para aumentar a robustez do modelo foram aplicadas técnicas de **Data Augmentation**.

Transformações utilizadas:

- Escala de cinza
- Filtros de contraste
- Preto e branco
- Outras variações visuais

Essas transformações ajudam o modelo a aprender padrões mesmo em diferentes condições de imagem.


---

# 🧠 4. Treinamento dos Modelos

Após a preparação do dataset, foram treinados **dois modelos utilizando YOLO**.

## Modelo 1 — Detecção de Componentes

Responsável por identificar **serviços da arquitetura**.

Exemplos:

- User
- CDN
- WAF
- Load Balancer
- Database

Esse modelo gera os **nodes da arquitetura**.

![Model detection AWS](stride_result/aws/aws_arch_components.jpg)


![Model detection AZURE](stride_result/azure/azure_arch_components.jpg)

---

## Modelo 2 — Detecção de Conexões

Responsável por identificar **setas e fluxos entre serviços**.

Esse modelo permite extrair as **relações entre componentes**, formando os **edges do grafo**.

![Model detection AWS](stride_result/aws/aws_arch_flow.jpg)


![Model detection AZURE](stride_result/azure/azure_arch_flow.jpg)

---

# 🤗 5. Publicação dos Modelos

Após o treinamento, os modelos foram publicados no **Hugging Face**.

Modelos publicados:

- Modelo de detecção de componentes
- Modelo de detecção de conexões

Isso permite:

- reutilização do modelo
- compartilhamento do projeto
- integração com pipelines de inferência

---

# 🔍 6. Inferência

Após a publicação, os modelos foram utilizados para **analisar novas arquiteturas**.

O processo funciona assim:

1️⃣ O modelo de **componentes** identifica os serviços  
2️⃣ O modelo de **conexões** identifica os fluxos  
3️⃣ Os resultados são combinados  

O resultado é um **grafo da arquitetura**.

---

# 🕸️ 7. Construção do Grafo

Após a inferência, foi realizado um **pós-processamento** para combinar os resultados.

Cada modelo gera:

Modelo de componentes → **Nodes**

Modelo de conexões → **Edges**

O resultado é um **grafo arquitetural** representando a estrutura do sistema.

![Graph AWS](stride_result/aws/aws_arch_solution_overlay.png)


![Graph AZURE](stride_result/azure/azure_arch_solution_overlay.png)


---

# 🧠 8. Interpretação com LLM

O grafo gerado é convertido em uma **representação textual estruturada**.

Essa representação é enviada para um **LLM da OpenAI** utilizando um **prompt estruturado**.

O modelo recebe:

- lista de componentes
- fluxos entre componentes
- estrutura geral da arquitetura

A partir disso o LLM **interpreta a arquitetura automaticamente**.

---

# 🔐 9. Modelagem de Ameaças com STRIDE

Após interpretar a arquitetura, o modelo aplica o framework **STRIDE**.

Categorias analisadas:

| Letra | Ameaça |
|------|------|
| S | Spoofing |
| T | Tampering |
| R | Repudiation |
| I | Information Disclosure |
| D | Denial of Service |
| E | Elevation of Privilege |

O sistema gera uma **lista de possíveis ameaças associadas à arquitetura**.

---

# 🏗️ Arquitetura da Solução

Fluxo completo do sistema:

Imagem de Arquitetura

YOLO — Detecção de Componentes

YOLO — Detecção de Conexões

Pós-processamento

Construção do Grafo
(nodes + edges)

Conversão para Texto

Prompt para LLM

OpenAI
Análise STRIDE
Lista de ameaças

---

# 🎯 Resultado Final

O sistema é capaz de:

✅ Interpretar diagramas automaticamente  
✅ Identificar serviços e fluxos  
✅ Construir o grafo da arquitetura  
✅ Aplicar STRIDE automaticamente  
✅ Gerar possíveis riscos de segurança

### 🔎 Exemplos de Análises Geradas

Abaixo estão exemplos de análises de ameaças geradas pelo sistema para arquiteturas cloud:

☁️ **AWS Architecture Analysis**  
➡️ [Ver resultado da análise STRIDE](stride_result/aws/dfd_report.md)

☁️ **Azure Architecture Analysis**  
➡️ [Ver resultado da análise STRIDE](stride_result/azure/dfd_report.md)

---

# 🤗 Modelos e Dataset

| Recurso | Link |
|------|------|
| 📦 Dataset component | https://huggingface.co/datasets/guillherms/stride-architecture-components-v1 |
| 📦 Dataset flow | https://huggingface.co/datasets/guillherms/stride-architecture-flows-v1 |
| 🧠 Component Detection Model | https://huggingface.co/guillherms/vision-architecture-analyzer-yolo11-detect |
| 🔗 Flow Detection Model | https://huggingface.co/guillherms/vision-architecture-analyzer-yolo11-pose |

---

# 🛠️ Tecnologias Utilizadas

- 🧠 **YOLO (Ultralytics)** — detecção de objetos
- 🏷 **Label Studio** — anotação do dataset
- 🐍 **Python** — pipeline de processamento
- 🤗 **Hugging Face** — publicação dos modelos
- 🤖 **OpenAI API** — interpretação da arquitetura
- 🔐 **STRIDE** — framework de modelagem de ameaças

