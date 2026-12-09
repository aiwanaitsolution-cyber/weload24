import Site from '../../components/Site';
export function generateStaticParams(){return ['services','business','rider','rental','vehicle-pricing','about','contact','booking'].map(page=>({page}))}
export default async function Page({params}){const {page}=await params;return <Site page={page}/>}
